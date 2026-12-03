#!/usr/bin/env python3
"""工程基线套件：在以 git 子模块引入基线的工程里，生成基线落地规范、配置、统一入口与门禁，并给落地项打分。

基线以子模块放在 <规范目录>/baseline，在工程根执行其中的套件：

  python3 <规范目录>/baseline/kit/kit.py init  --target . --product <产品名>  探测语言，写出参数清单 engineering-kit.toml，再执行 apply
  python3 <规范目录>/baseline/kit/kit.py apply --target . [--force]  按参数生成托管文件与托管块；本地改过的不覆盖，--force 才覆盖
  python3 <规范目录>/baseline/kit/kit.py check --target . [--run]    核对漂移并给落地项打分；--run 另跑 tool/code_style.sh check
  python3 <规范目录>/baseline/kit/kit.py format-commit --target .   只含格式化的本地提交，并登记进 .git-blame-ignore-revs

用法与参数见同目录 README.md。
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10 及更早没有 tomllib
    raise SystemExit(
        "工程基线套件需要 Python 3.11 或更高版本（用到标准库 tomllib）"
    ) from None
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATES = HERE / "templates"
MANIFEST = "engineering-kit.toml"
LOCK = "engineering-kit.lock"
KIT_VERSION = 2
# 规范与配置都读目标工程钉住的基线子模块，不复制规范；配置写到仓根时只换首行说明。
BASELINE_URL = "https://github.com/silicicsoft/engineering-baseline.git"
GENERATED_HEADER = "由工程基线套件生成，不在本仓手改。"
AGENTS_LIMIT_BYTES = 12288
AGENTS_LIMIT_LINES = 200

LANGUAGE_SUFFIXES = {
    ".dart": "dart",
    ".kt": "kotlin",
    ".kts": "kotlin",
    ".swift": "swift",
    ".py": "python",
    ".sh": "shell",
    ".bash": "shell",
}
GENERATED_SUFFIXES = (".g.dart", ".freezed.dart", ".gr.dart", ".mocks.dart")
# 基线代码风格规范 1.2 规定统一入口跳过的目录，任一层级出现都跳过。
SKIPPED_DIRS = (
    "third_party",
    "third-party",
    "vendor",
    "node_modules",
    "dependencies",
    "external",
    "generated",
)
ADOPTION_FILES = {"snake": "baseline_adoption.md", "kebab": "baseline-adoption.md"}
# 参数 doc_types 的键与它在基线文档类型中的叫法。
DOC_TYPES = {
    "decisions": "决策记录",
    "guides": "指南",
    "architecture": "设计说明：架构",
    "features": "设计说明：功能说明",
    "api": "设计说明：接口说明",
    "research": "调研",
    "issues": "复盘：问题记录",
    "records": "留档",
}
# 参数清单 [readme] 的字段与类型：README 的译文与版权节（基线 README 写作规范 3.4 与第 5 章）。
README_FIELDS = {
    "copyright_holder": str,
    "copyright_year": str,
    "license": str,
    "translations": list,
    "feedback": str,
}
LOCALE = re.compile(r"^[a-z]{2,3}(?:-[A-Z][a-z]{3})?(?:-(?:[A-Z]{2}|\d{3}))?$")
YEAR = re.compile(r"^\d{4}(?:[–-]\d{4})?$")
# 规范骨架（基线规范编写规范第 3 至 5 章）。
FENCE_LINE = re.compile(r"^\s{0,3}(```|~~~)")
HEADING_LINE = re.compile(r"^(#{1,6}) (.+?)\s*$")
MODAL_SUBSTITUTE = re.compile(r"必须|务必|严禁|禁止|不得(?!不)")
TYPE_SUFFIX = re.compile(
    r"[-_](?:standards?|guidelines?|policy|spec|golden[-_]path|conventions?)\.md$"
)
DOC_NAMES = {
    "snake": re.compile(r"^[a-z][a-z0-9]*(?:_[a-z0-9]+)*\.md$"),
    "kebab": re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*\.md$"),
}
TERMS_LINK = "authoring.md#5-用词"


class KitError(Exception):
    pass


# ---------------------------------------------------------------- 模板


def render(text: str, context: dict) -> str:
    """{{名}} 替换为值；{{#if 名}}…{{/if}} 与 {{#unless 名}}…{{/unless}} 按真假保留，可嵌套（由内向外展开）。"""
    block = re.compile(
        r"\{\{#(if|unless) ([a-z_]+)\}\}((?:(?!\{\{#(?:if|unless) ).)*?)\{\{/\1\}\}",
        re.DOTALL,
    )
    while True:
        changed = block.sub(
            lambda m: (
                m.group(3)
                if bool(context.get(m.group(2))) == (m.group(1) == "if")
                else ""
            ),
            text,
        )
        if changed == text:
            break
        text = changed

    def value(m: re.Match) -> str:
        if m.group(1) not in context:
            raise KitError(f"模板缺少参数 {m.group(1)}")
        return str(context[m.group(1)])

    text = re.sub(r"\{\{([a-z_]+)\}\}", value, text)
    # 条件块去掉后可能留下连续空行，收成一行。
    return re.sub(r"\n{3,}", "\n\n", text)


def template(name: str, context: dict) -> str:
    text = render((TEMPLATES / name).read_text(encoding="utf-8"), context)
    # 按语言取舍的小节写作 “### 2.@ 标题”，渲染后按出现顺序从 2.2 起编号。
    counter = iter(range(2, 100))
    return re.sub(
        r"^### 2\.@ ", lambda _: f"### 2.{next(counter)} ", text, flags=re.MULTILINE
    )


# ---------------------------------------------------------------- 目标工程


def git(target: Path, *args: str, check: bool = True) -> str:
    result = subprocess.run(
        ["git", "-C", str(target), *args], capture_output=True, text=True, check=False
    )
    if check and result.returncode:
        raise KitError(f"git {' '.join(args)} 失败：{result.stderr.strip()}")
    return result.stdout


def tracked_files(target: Path) -> list[str]:
    out = git(target, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    return [
        p
        for p in out.split("\0")
        if p and (target / p).is_file() and not (target / p).is_symlink()
    ]


def submodules(target: Path) -> list[str]:
    if not (target / ".gitmodules").is_file():
        return []
    out = git(
        target,
        "config",
        "-f",
        ".gitmodules",
        "--get-regexp",
        r"^submodule\..*\.path$",
        check=False,
    )
    return [line.split(" ", 1)[1] for line in out.splitlines() if " " in line]


def detect_languages(target: Path, skip: list[str]) -> set[str]:
    found = set()
    prefixes = tuple(
        s.rstrip("/") + "/" for s in [*skip, *submodules(target), "build", ".dart_tool"]
    )
    for path in tracked_files(target):
        if (
            path.startswith(prefixes)
            or "/build/" in path
            or any(f"/{d}/" in f"/{path}" for d in SKIPPED_DIRS)
            or path.endswith(GENERATED_SUFFIXES)
        ):
            continue
        suffix = Path(path).suffix
        if suffix in LANGUAGE_SUFFIXES:
            found.add(LANGUAGE_SUFFIXES[suffix])
        elif not suffix and Path(path).name not in ("gradlew",):
            head = (target / path).read_bytes()[:64]
            if re.match(rb"#!.*[/ ](ba)?sh(\s|$)", head):
                found.add("shell")
    return found


@dataclass
class Manifest:
    product: str
    standards_dir: str
    doc_naming: str = "snake"
    flutter_sdk: str = ".fvm/flutter_sdk"
    python_target: str = "py39"
    skip: list[str] = field(default_factory=list)
    doc_types: dict[str, str] = field(default_factory=dict)
    doc_management: str = ""
    agents_ownership: list[dict[str, str]] = field(default_factory=list)
    readme: dict = field(default_factory=dict)

    @classmethod
    def load(cls, target: Path) -> Manifest:
        path = target / MANIFEST
        if not path.is_file():
            raise KitError(f"{target} 没有 {MANIFEST}；先运行 init")
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        version = data.pop("version", None)
        if version == 1:
            raise KitError(
                f"{MANIFEST} 是第 1 版：删去 readme_standard（README 规范已在 baseline/），version 改为 {KIT_VERSION}"
            )
        if version != KIT_VERSION:
            raise KitError(f"{MANIFEST} 的 version 应为 {KIT_VERSION}")
        unknown = set(data) - set(cls.__dataclass_fields__)
        if unknown:
            raise KitError(f"{MANIFEST} 有未知参数：{', '.join(sorted(unknown))}")
        manifest = cls(**data)
        if manifest.doc_naming not in ADOPTION_FILES:
            raise KitError("doc_naming 只能是 snake 或 kebab")
        unknown = set(manifest.doc_types) - set(DOC_TYPES)
        if unknown:
            raise KitError(
                f"doc_types 只能用 {'、'.join(DOC_TYPES)}，不认识：{'、'.join(sorted(unknown))}"
            )
        readme = manifest.readme
        unknown = set(readme) - set(README_FIELDS)
        if unknown:
            raise KitError(f"[readme] 有未知参数：{', '.join(sorted(unknown))}")
        for key, kind in README_FIELDS.items():
            if key in readme and not isinstance(readme[key], kind):
                raise KitError(
                    f"[readme] 的 {key} 应为{'字符串' if kind is str else '列表'}"
                )
        bad = [
            str(locale)
            for locale in readme.get("translations", [])
            if not isinstance(locale, str) or not LOCALE.match(locale)
        ]
        if bad:
            raise KitError(
                f"[readme] 的 translations 写 BCP 47 locale（如 en、zh-TW），不认识：{'、'.join(bad)}"
            )
        if readme.get("copyright_holder") and not YEAR.match(
            readme.get("copyright_year", "")
        ):
            raise KitError(
                "[readme] 填了 copyright_holder 时，copyright_year 写首次发布的年份，如 2026 或 2026–2028"
            )
        return manifest


def relative(from_dir: str, to_path: str) -> str:
    path, _, anchor = to_path.partition("#")
    rel = os.path.relpath(path, from_dir)
    return rel + ("#" + anchor if anchor else "")


def baseline_dir(target: Path, m: Manifest) -> Path:
    """基线子模块的检出位置：<规范目录>/baseline。"""
    path = target / m.standards_dir / "baseline"
    if not (path / "README.md").is_file():
        raise KitError(
            f"{path.relative_to(target)} 下没有基线；先运行 git submodule add {BASELINE_URL} "
            f"{m.standards_dir}/baseline，已登记的运行 git submodule update --init"
        )
    return path


def baseline_rows(baseline: Path) -> str:
    """规范索引里的基线清单取自基线自己的索引，链接改成相对规范目录。"""
    index = (baseline / "README.md").read_text(encoding="utf-8")
    section = index.split("## 规范", 1)[1].split("\n## ", 1)[0]
    rows = [line for line in section.splitlines() if line.startswith("| [")]
    if not rows:
        raise KitError("基线索引里没有规范清单")
    return "\n".join(re.sub(r"\]\(([^)#]+)", r"](baseline/\1", row) for row in rows)


def config_copy(baseline: Path, name: str) -> str:
    """基线的唯一配置：首行说明换成套件说明，其余原样。"""
    lines = (
        (baseline / "configs" / name)
        .read_text(encoding="utf-8")
        .splitlines(keepends=True)
    )
    if not lines[0].startswith("#"):
        raise KitError(f"{name} 首行应是说明注释")
    return f"# {GENERATED_HEADER}\n" + "".join(lines[1:])


def copyright_section(readme: dict, locale: str) -> tuple[str, list[str]] | None:
    """README 版权节的标题与正文各段；只有中文默认页与英文页有固定写法，其余译文返回 None。"""
    holder = readme.get("copyright_holder", "")
    year = readme.get("copyright_year", "")
    license_id = readme.get("license", "")
    if locale == "zh":
        if license_id:
            return "版权", [
                f"版权所有 © {year} {holder}。以 [{license_id} 许可](LICENSE)发布。"
            ]
        return "版权", [
            f"版权所有 © {year} {holder}。保留所有权利。",
            f"本仓库为 {holder} 的专有资料，未经书面许可不得复制、分发或使用。",
        ]
    if locale == "en":
        end = "" if holder.endswith(".") else "."
        if license_id:
            return "Copyright", [
                f"Copyright © {year} {holder}{end} Released under the [{license_id} License](LICENSE)."
            ]
        return "Copyright", [
            f"Copyright © {year} {holder}{end} All rights reserved.",
            (
                f"This repository is proprietary to {holder}{end} No part of it may be copied, "
                "distributed, or used without prior written permission."
            ),
        ]
    return None


def readme_pages(readme: dict) -> list[tuple[str, str]]:
    """默认页与各译文：(文件名, locale)；默认页是中文。"""
    return [("README.md", "zh")] + [
        (f"README.{locale}.md", locale) for locale in readme.get("translations", [])
    ]


def copyright_block(readme: dict) -> str:
    pages = [
        (name, section)
        for name, locale in readme_pages(readme)
        if (section := copyright_section(readme, locale))
    ]
    return "\n\n".join(
        (f"<!-- {name} -->\n" if len(pages) > 1 else "")
        + f"## {title}\n\n"
        + "\n\n".join(lines)
        for name, (title, lines) in pages
    )


def context_for(target: Path, m: Manifest) -> dict:
    languages = detect_languages(target, m.skip)
    adoption = ADOPTION_FILES[m.doc_naming]
    std = m.standards_dir
    subs = submodules(target)
    # 已被内置规则覆盖的目录（build、.dart_tool、ios/Pods 与基线 1.2 的目录）不再列出，免得 case 分支重复。
    covered = {"build", ".dart_tool", *SKIPPED_DIRS}
    extra_skip = [
        s
        for s in m.skip
        if s != "ios/Pods/" and not covered & set(s.strip("/").split("/"))
    ]
    skip_dirs = ["build/", ".dart_tool/", "ios/Pods/", *extra_skip]
    rows = [("规范", std)] + [
        (label, m.doc_types[key])
        for key, label in DOC_TYPES.items()
        if key in m.doc_types
    ]
    deviation = "或".join(
        label.split("：")[-1]
        for key, label in DOC_TYPES.items()
        if key in ("features", "issues") and key in m.doc_types
    )
    ownership = []
    for row in m.agents_ownership:
        if (
            set(row) - {"content", "links", "note"}
            or not row.get("content")
            or not row.get("links")
        ):
            raise KitError(
                "agents_ownership 每组应有 content 与 links（[[标题, 路径], …]），可选 note"
            )
        links = "、".join(
            f"[{title}]({relative(std, path)})" for title, path in row["links"]
        )
        ownership.append(
            f"| {row['content']} | {links}{'；' + row['note'] if row.get('note') else ''} |"
        )
    return {
        "product": m.product,
        "standards_dir": std,
        "adoption_file": adoption,
        "adoption_link": f"{std}/{adoption}",
        "baseline_link": f"{std}/baseline",
        "code_style_link": f"{std}/baseline/code-style.md 与 {std}/{adoption}",
        "baseline_rows": baseline_rows(baseline_dir(target, m)),
        "snake_naming": m.doc_naming == "snake",
        "naming_rule": "小写英文单词与下划线"
        if m.doc_naming == "snake"
        else "小写英文单词与连字符",
        "decision_name": "NNNN_<主题>.md"
        if m.doc_naming == "snake"
        else "NNNN-<主题>.md",
        "doc_type_rows": "\n".join(f"| {a} | `{b}/` |" for a, b in rows),
        "deviation_place": deviation or "设计说明",
        "doc_management_link": relative(std, m.doc_management)
        if m.doc_management
        else "",
        "ownership_rows": "\n".join(ownership),
        "has_copyright": bool(m.readme.get("copyright_holder")),
        "readme_holder": m.readme.get("copyright_holder", ""),
        "readme_license": m.readme.get("license", ""),
        "readme_feedback": m.readme.get("feedback", ""),
        "has_translations": bool(m.readme.get("translations")),
        "translation_files": "、".join(
            f"`README.{locale}.md`" for locale in m.readme.get("translations", [])
        ),
        "other_translations": "、".join(
            f"`README.{locale}.md`"
            for locale in m.readme.get("translations", [])
            if locale != "en"
        ),
        "copyright_block": copyright_block(m.readme)
        if m.readme.get("copyright_holder")
        else "",
        "skip_dirs": "、".join(f"`{s}`" for s in skip_dirs),
        "submodules": "、".join(f"`{s}`" for s in subs),
        "has_submodules": bool(subs),
        "skip_case": " | ".join(f"{s.rstrip('/')}/*" for s in extra_skip),
        "flutter_sdk": m.flutter_sdk,
        "python_target": m.python_target,
        "python_version": m.python_target[2] + "." + m.python_target[3:],
        "has_dart": "dart" in languages,
        "has_kotlin": "kotlin" in languages,
        "has_swift": "swift" in languages,
        "has_python": "python" in languages,
        "has_shell": "shell" in languages,
        "has_project_git": (target / "project_git.sh").is_file(),
        "config_files": "、".join(
            f"`{name}`"
            for name, lang in [
                (".editorconfig", None),
                ("analysis_options.yaml", "dart"),
                (".swift-format", "swift"),
                ("ruff.toml", "python"),
                (".shellcheckrc", "shell"),
            ]
            if lang is None or lang in languages
        ),
    }


# ---------------------------------------------------------------- 托管文件与托管块


@dataclass
class Managed:
    path: str
    content: str  # 文件的全部内容，或托管块的内容（含标记）
    block: tuple[str, str] | None = None  # 托管块的起止标记
    anchor: str | None = None  # 托管块不存在时插在这行之前；None 则追加到末尾
    mode: int | None = None
    line: bool = False  # 托管行：content 应紧挨在 anchor 这一行之前


def managed_items(target: Path, m: Manifest) -> list[Managed]:
    ctx = context_for(target, m)
    std = m.standards_dir
    baseline = baseline_dir(target, m)
    items: list[Managed] = []
    items += [
        Managed(f"{std}/{ctx['adoption_file']}", template("docs/adoption.md", ctx)),
        Managed(
            "tool/code_style.sh", template("tool/code_style.sh.tmpl", ctx), mode=0o755
        ),
        Managed(
            ".editorconfig",
            config_copy(baseline, "editorconfig")
            + (TEMPLATES / "config/editorconfig-extra").read_text(encoding="utf-8"),
        ),
    ]
    if ctx["has_swift"]:
        items.append(
            Managed(
                ".swift-format",
                (baseline / "configs/swift-format.json").read_text(encoding="utf-8"),
            )
        )
    if ctx["has_python"]:
        items.append(Managed("ruff.toml", template("config/ruff.toml.tmpl", ctx)))
    if ctx["has_shell"]:
        items.append(Managed(".shellcheckrc", config_copy(baseline, "shellcheckrc")))
    md = ("<!-- engineering-kit:begin", "<!-- engineering-kit:end -->")
    sh = ("# engineering-kit:begin", "# engineering-kit:end")
    items += [
        Managed("AGENTS.md#block", template("blocks/agents.md", ctx), block=md),
        Managed(
            f"{std}/README.md#block",
            template("blocks/standards_index.md", ctx),
            block=md,
        ),
        Managed(".gitignore#block", template("blocks/gitignore", ctx), block=sh),
    ]
    if ctx["has_project_git"]:
        items.append(
            Managed(
                "project_git.sh#block",
                template("blocks/project_git_gate.sh.tmpl", ctx),
                block=sh,
                anchor="commit_if_needed() {",
            )
        )
        items.append(
            Managed(
                "project_git.sh#call",
                '  check_staged_code_style "$repo_dir" "$repo_name"\n',
                anchor='  run_cmd git -C "$repo_dir" commit -F "$commit_file"',
                line=True,
            )
        )
    return items


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def find_block(text: str, markers: tuple[str, str]) -> tuple[int, int] | None:
    start = text.find(markers[0])
    if start < 0:
        return None
    end = text.find(markers[1], start)
    if end < 0:
        raise KitError(f"托管块缺少结束标记 {markers[1]}")
    end = text.index("\n", end) + 1 if "\n" in text[end:] else len(text)
    return start, end


def file_of(item: Managed) -> str:
    return item.path.split("#", 1)[0]


def current_part(target: Path, item: Managed) -> str | None:
    path = target / file_of(item)
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8")
    if item.line:
        return item.content if item.content + item.anchor in text else None
    if item.block is None:
        return text
    span = find_block(text, item.block)
    return text[span[0] : span[1]] if span else None


def write_part(target: Path, item: Managed) -> None:
    path = target / file_of(item)
    path.parent.mkdir(parents=True, exist_ok=True)
    if item.line:
        text = path.read_text(encoding="utf-8")
        if item.anchor not in text:
            raise KitError(
                f"{path.name} 里找不到 {item.anchor.strip()}，无法接入门禁，需手工接入"
            )
        path.write_text(
            text.replace(item.anchor, item.content + item.anchor, 1), encoding="utf-8"
        )
    elif item.block is None:
        path.write_text(item.content, encoding="utf-8")
    else:
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        span = find_block(text, item.block)
        if span:
            text = text[: span[0]] + item.content + text[span[1] :]
        elif item.anchor and item.anchor in text:
            index = text.index(item.anchor)
            text = text[:index] + item.content + "\n" + text[index:]
        else:
            text = text.rstrip("\n") + ("\n\n" if text.strip() else "") + item.content
        path.write_text(text, encoding="utf-8")
    if item.mode is not None:
        path.chmod(item.mode)


def state_of(target: Path, item: Managed, locked: dict) -> str:
    """ok：与模板一致；missing：不存在；outdated：仍是上次生成的样子、模板已更新；modified：本地改过。"""
    current = current_part(target, item)
    if current is None:
        return "missing"
    if current == item.content:
        return "ok"
    if locked.get(item.path) == sha(current):
        return "outdated"
    return "modified"


def load_lock(target: Path) -> dict:
    path = target / LOCK
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8")).get("files", {})


def baseline_commit(target: Path, m: Manifest) -> str:
    return (
        git(baseline_dir(target, m), "rev-parse", "HEAD", check=False).strip()
        or "unknown"
    )


def submodule_url(target: Path, path: str) -> str | None:
    """.gitmodules 里登记在 path 上的子模块地址；没登记返回 None。"""
    if not (target / ".gitmodules").is_file():
        return None
    out = git(
        target,
        "config",
        "-f",
        ".gitmodules",
        "--get-regexp",
        r"^submodule\..*\.path$",
        check=False,
    )
    for line in out.splitlines():
        key, _, value = line.partition(" ")
        if value == path:
            name = key[len("submodule.") : -len(".path")]
            return git(
                target,
                "config",
                "-f",
                ".gitmodules",
                f"submodule.{name}.url",
                check=False,
            ).strip()
    return None


# ---------------------------------------------------------------- 规范与 README 的核对


def visible_lines(text: str):
    """围栏代码块之外的行：(行号, 内容)。"""
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        marker = FENCE_LINE.match(line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif fence == token:
                fence = None
            continue
        if fence is None:
            yield number, line


def skeleton_issues(text: str, terms: bool = True) -> list[str]:
    """一篇规范的标题、用词说明、章节编号、替代用词与“验证”章（规范编写规范第 3.1、4、5 章）。"""
    issues = []
    first = next(
        (
            line
            for line in text.splitlines()
            if line.strip() and not line.lstrip().startswith("<!--")
        ),
        "",
    )
    if not (first.startswith("# ") and first.rstrip().endswith("规范")):
        issues.append("标题应写作“# <主题>规范”")
    if terms and TERMS_LINK not in text:
        issues.append("缺少用词说明（链接规范编写规范第 5 章）")
    chapters: list[list] = []  # [标题, 子节数]
    for number, line in visible_lines(text):
        heading = HEADING_LINE.match(line)
        if heading:
            level, title = len(heading[1]), heading[2]
            if level == 2:
                expected = len(chapters) + 1
                if not re.match(rf"{expected} \S", title):
                    issues.append(
                        f"第 {number} 行：章标题应写作“## {expected} 标题”，实为“{line}”"
                    )
                chapters.append([title, 0])
            elif level == 3:
                chapter = len(chapters)
                section = chapters[-1][1] + 1 if chapters else 1
                if not chapters or not re.match(rf"{chapter}\.{section} \S", title):
                    issues.append(
                        f"第 {number} 行：节标题应写作“### {chapter}.{section} 标题”，实为“{line}”"
                    )
                if chapters:
                    chapters[-1][1] += 1
            elif level >= 4:
                issues.append(f"第 {number} 行：标题最多用到三级")
        scanned = re.sub(r"“[^”\n]*”|「[^」\n]*」", "", re.sub(r"`[^`\n]*`", "", line))
        for word in MODAL_SUBSTITUTE.findall(scanned):
            issues.append(f"第 {number} 行：用“应／不应”代替“{word}”")
    for index, (title, sections) in enumerate(chapters, 1):
        if sections == 1:
            issues.append(f"第 {index} 章“{title}”只有一个子节，应取消该子节")
    if not any("验证" in title for title, _ in chapters):
        issues.append("缺少“验证”章")
    return issues


def standard_files(target: Path, m: Manifest) -> list[Path]:
    """规范目录下本仓的规范：除索引、落地规范、基线与其他子模块、文档类型目录和与正文同名的资源目录。"""
    std = target / m.standards_dir
    if not std.is_dir():
        return []
    excluded = [std / "baseline", *(target / s for s in submodules(target))] + [
        target / d
        for d in m.doc_types.values()
        if (target / d).resolve() != std.resolve()
        and (target / d).resolve().is_relative_to(std.resolve())
    ]
    adoption = std / ADOPTION_FILES[m.doc_naming]
    files = []
    for path in sorted(std.rglob("*.md")):
        if (
            path.name == "README.md"
            or path == adoption
            or any(path.is_relative_to(e) for e in excluded)
        ):
            continue
        parts = path.relative_to(std).parts
        if any(
            (std / Path(*parts[:i])).with_suffix(".md").is_file()
            for i in range(1, len(parts))
        ):
            continue
        files.append(path)
    return files


def standards_issues(target: Path, m: Manifest) -> list[str]:
    std = target / m.standards_dir
    index = std / "README.md"
    listed = index.read_text(encoding="utf-8") if index.is_file() else ""
    issues = []
    for path in standard_files(target, m):
        name = path.relative_to(target).as_posix()
        if not DOC_NAMES[m.doc_naming].match(path.name):
            rule = (
                "小写英文单词与下划线"
                if m.doc_naming == "snake"
                else "小写英文单词与连字符"
            )
            issues.append(f"{name}：文件名应为{rule}")
        if TYPE_SUFFIX.search(path.name):
            issues.append(f"{name}：文件名不应带类型后缀")
        issues += [
            f"{name}：{issue}"
            for issue in skeleton_issues(path.read_text(encoding="utf-8"))
        ]
        link = path.relative_to(std).as_posix()
        if f"]({link})" not in listed and f"]({link}#" not in listed:
            issues.append(f"{name}：规范索引 {m.standards_dir}/README.md 没有列出")
    return issues


def readme_issues(target: Path, m: Manifest) -> list[str]:
    """README 与各译文的最后一节是版权节，写法与落地规范第 4 章一致。"""
    readme = m.readme
    if not readme.get("copyright_holder"):
        return [f"{MANIFEST} 的 [readme] 没有填写 copyright_holder 与 copyright_year"]
    issues = []
    for name, locale in readme_pages(readme):
        path = target / name
        if not path.is_file():
            issues.append(f"缺少 {name}")
            continue
        text = path.read_text(encoding="utf-8")
        last = None
        for number, line in visible_lines(text):
            if line.startswith("## "):
                last = (line[3:].strip(), number)
        body = "\n".join(text.splitlines()[last[1] :]) if last else ""
        expected = copyright_section(readme, locale)
        if expected:
            title, lines = expected
            if not last or last[0] != title:
                issues.append(f"{name}：最后一节应是“## {title}”")
            elif any(line not in body for line in lines):
                issues.append(f"{name}：版权节应逐字采用基线落地规范第 4 章的写法")
        else:
            mark = f"© {readme['copyright_year']} {readme['copyright_holder']}"
            if mark not in body:
                issues.append(f"{name}：最后一节应是版权节，写明“{mark}”")
    return issues


# ---------------------------------------------------------------- 命令


def cmd_init(target: Path, product: str, standards_dir: str) -> int:
    """standards_dir 是基线子模块的上一级目录，相对工程根。"""
    path = target / MANIFEST
    if path.exists():
        raise KitError(f"{path} 已存在，直接运行 apply")
    path.write_text(
        template(
            "manifest.toml",
            {
                "product": product,
                "standards_dir": standards_dir,
                "year": str(datetime.date.today().year),
            },
        ),
        encoding="utf-8",
    )
    print(f"已写出 {MANIFEST}，按需补充 doc_types、skip 等参数后再运行 apply")
    return cmd_apply(target, force=False)


def cmd_apply(target: Path, force: bool) -> int:
    m = Manifest.load(target)
    locked = load_lock(target)
    items = managed_items(target, m)
    results, conflicts, lock = [], [], {}
    for item in items:
        state = state_of(target, item, locked)
        if state == "modified" and not force:
            conflicts.append(item.path)
            current = current_part(target, item)
            lock[item.path] = locked.get(item.path, sha(current or ""))
            results.append((item.path, "conflict"))
            continue
        if state != "ok":
            write_part(target, item)
        lock[item.path] = sha(item.content)
        results.append(
            (item.path, {"ok": "unchanged", "missing": "created"}.get(state, "updated"))
        )
    # 只有整份生成的文件会因参数或语言变化而不再生成；托管块与托管行留在原文件里，不自动删除。
    inside = f"{m.standards_dir}/baseline/"
    stale = [
        p for p in locked if p not in lock and "#" not in p and not p.startswith(inside)
    ]
    for path in stale:
        file = target / path
        if file.is_file() and sha(file.read_text(encoding="utf-8")) == locked[path]:
            file.unlink()
            results.append((path, "removed"))
        elif file.exists():
            conflicts.append(path)
            results.append((path, "conflict"))
    (target / LOCK).write_text(
        json.dumps(
            {
                "kit_version": KIT_VERSION,
                "baseline_commit": baseline_commit(target, m),
                "files": lock,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print("engineering_kit apply")
    for path, result in results:
        print(f"  {result:<10} {path}")
    if conflicts:
        print(
            "summary\n  status    conflict：上列文件在本仓被改过，未覆盖；核对后把改动改回套件模板，或用 --force 覆盖"
        )
        return 1
    print("summary\n  status    ok")
    return 0


def cmd_check(target: Path, run: bool) -> int:
    m = Manifest.load(target)
    locked = load_lock(target)
    checks: list[tuple[str, bool, str | list[str]]] = []
    path = f"{m.standards_dir}/baseline"
    url = submodule_url(target, path)
    gitlink = git(target, "ls-files", "-s", "--", path, check=False).startswith(
        "160000"
    )
    checks.append(
        (
            f"基线以子模块接入 {path}",
            bool(url)
            and url.rstrip("/").removesuffix(".git").endswith("/engineering-baseline")
            and gitlink,
            f".gitmodules 地址 {url or '未登记'}，gitlink {'存在' if gitlink else '缺失'}",
        )
    )
    for item in managed_items(target, m):
        state = state_of(target, item, locked)
        checks.append(
            (
                f"托管 {item.path}",
                state == "ok",
                {
                    "ok": "",
                    "missing": "缺失，运行 apply",
                    "outdated": "模板已更新，运行 apply",
                    "modified": "本仓改过，应改回或改套件模板",
                }[state],
            )
        )
    files = tracked_files(target)
    claude = [
        p
        for p in files
        if re.search(r"(^|/)CLAUDE(\.local)?\.md$", p)
        and not p.startswith(tuple(s + "/" for s in submodules(target)))
    ]
    checks.append(("没有 CLAUDE 系列文件", not claude, "、".join(claude)))
    agents = target / "AGENTS.md"
    if agents.is_file():
        data = agents.read_bytes()
        fits = (
            len(data) <= AGENTS_LIMIT_BYTES and data.count(b"\n") <= AGENTS_LIMIT_LINES
        )
        checks.append(
            (
                "AGENTS.md 不超过 12 KiB 与 200 行",
                fits,
                f"{len(data)} 字节、{data.count(b'\n')} 行",
            )
        )
    else:
        checks.append(("AGENTS.md 存在", False, "缺失"))
    personal = bool(git(target, "ls-files", ".claude/settings.local.json").strip())
    checks.append(
        (
            ".claude/settings.local.json 未入库",
            not personal,
            "git rm --cached 后由 .gitignore 忽略" if personal else "",
        )
    )
    skills = target / ".agents" / "skills"
    if skills.is_dir():
        missing = (
            [
                d.name
                for d in skills.iterdir()
                if d.is_dir()
                and os.readlink(target / ".claude/skills" / d.name)
                != f"../../.agents/skills/{d.name}"
            ]
            if (target / ".claude/skills").is_dir()
            else [".claude/skills"]
        )
        checks.append(
            ("每个 Skill 都有 .claude/skills 相对软链", not missing, "、".join(missing))
        )
    issues = standards_issues(target, m)
    checks.append(("规范目录下的规范符合规范编写规范", not issues, issues))
    issues = readme_issues(target, m)
    checks.append(("README 的版权节与落地规范一致", not issues, issues))
    ignore = target / ".git-blame-ignore-revs"
    if ignore.is_file():
        revs = [
            line.strip()
            for line in ignore.read_text(encoding="utf-8").splitlines()
            if re.fullmatch(r"[0-9a-f]{40}", line.strip())
        ]
        absent = [
            r[:12]
            for r in revs
            if git(target, "cat-file", "-t", r, check=False).strip() != "commit"
        ]
        checks.append(
            (".git-blame-ignore-revs 的提交都存在", not absent, "、".join(absent))
        )
    if run:
        result = subprocess.run(
            ["bash", str(target / "tool/code_style.sh"), "check"],
            cwd=target,
            capture_output=True,
            text=True,
            check=False,
        )
        checks.append(
            (
                "tool/code_style.sh check 通过",
                result.returncode == 0,
                ""
                if result.returncode == 0
                else result.stdout.strip().splitlines()[-1],
            )
        )
    passed = sum(1 for _, ok, _ in checks if ok)
    print("engineering_kit check")
    for name, ok, detail in checks:
        if isinstance(detail, list):
            print(
                f"  {'ok' if ok else 'failed':<7} {name}{f'：{len(detail)} 处' if detail else ''}"
            )
            for issue in detail:
                print(f"          - {issue}")
            continue
        print(
            f"  {'ok' if ok else 'failed':<7} {name}{'：' + detail if detail and not ok else ''}"
        )
    print(
        f"summary\n  score     {passed}/{len(checks)}\n  status    {'ok' if passed == len(checks) else 'failed'}"
    )
    return 0 if passed == len(checks) else 1


def cmd_format_commit(target: Path) -> int:
    if git(target, "diff", "--cached", "--name-only").strip():
        raise KitError("暂存区有改动；格式化提交只应包含格式化，先处理暂存区")
    dirty = {line[3:] for line in git(target, "status", "--porcelain").splitlines()}
    clean = [p for p in tracked_files(target) if p not in dirty]
    if not (target / "tool/code_style.sh").is_file():
        raise KitError("目标工程没有 tool/code_style.sh；先运行 apply")
    subprocess.run(
        ["bash", "tool/code_style.sh", "format", "--", *clean], cwd=target, check=False
    )
    changed = [
        p for p in git(target, "diff", "--name-only").splitlines() if p in set(clean)
    ]
    if not changed:
        print("没有需要格式化的文件")
        return 0
    message = f"- 按代码风格规范整仓格式化 {len(changed)} 个文件，不含逻辑改动\n- 本提交登记进 .git-blame-ignore-revs，git blame 可跳过\n"
    subprocess.run(
        ["git", "-C", str(target), "commit", "-q", "-F", "-", "--", *changed],
        input=message,
        text=True,
        check=True,
    )
    commit = git(target, "rev-parse", "HEAD").strip()
    ignore = target / ".git-blame-ignore-revs"
    header = "# 只含格式化、不含逻辑改动的提交；git config blame.ignoreRevsFile .git-blame-ignore-revs 后 git blame 跳过它们。\n"
    text = ignore.read_text(encoding="utf-8") if ignore.is_file() else header
    ignore.write_text(text.rstrip("\n") + f"\n{commit}\n", encoding="utf-8")
    print(
        f"已提交 {commit[:12]}（{len(changed)} 个文件），并登记进 .git-blame-ignore-revs（该文件留给下一次提交）"
    )
    return 0


def pinned_standards_dir(target: Path) -> str:
    """套件要从目标工程钉住的基线子模块里运行，生成内容才对应该工程的基线版本。"""
    baseline = HERE.parent.resolve()
    if baseline.name != "baseline" or not baseline.is_relative_to(target):
        raise KitError(
            f"请在目标工程里运行它自己的基线子模块中的套件：先 git submodule add {BASELINE_URL} "
            "<规范目录>/baseline，再运行 python3 <规范目录>/baseline/kit/kit.py"
        )
    return baseline.parent.relative_to(target).as_posix()


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("command", choices=["init", "apply", "check", "format-commit"])
    parser.add_argument("--target", type=Path, help="目标工程根（Git 根）")
    parser.add_argument(
        "--force", action="store_true", help="apply：覆盖本地改过的托管文件"
    )
    parser.add_argument(
        "--run", action="store_true", help="check：另跑 tool/code_style.sh check"
    )
    parser.add_argument("--product", help="init：产品展示名")
    args = parser.parse_args()
    if args.target is None:
        parser.error("需要 --target")
    target = args.target.resolve()
    try:
        if git(target, "rev-parse", "--show-toplevel").strip() != str(target):
            raise KitError(f"{target} 不是 Git 根")
        standards_dir = pinned_standards_dir(target)
        if args.command == "init":
            if not args.product:
                raise KitError("init 需要 --product")
            return cmd_init(target, args.product, standards_dir)
        if args.command in ("apply", "check"):
            expected = Manifest.load(target).standards_dir
            if standards_dir != expected:
                raise KitError(
                    f"参数清单的规范目录是 {expected}，应运行 {expected}/baseline/kit/kit.py"
                )
        if args.command == "apply":
            return cmd_apply(target, args.force)
        if args.command == "check":
            return cmd_check(target, args.run)
        return cmd_format_commit(target)
    except (KitError, OSError, tomllib.TOMLDecodeError, json.JSONDecodeError) as error:
        print(f"[engineering_kit][ERROR] {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
