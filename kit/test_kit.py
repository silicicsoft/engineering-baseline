#!/usr/bin/env python3
"""工程基线套件的回归：模板渲染、子模块接入、生成与升级、本地改动保护、门禁接入、落地打分，以及基线与生成文档的链接完整。"""

from __future__ import annotations

import contextlib
import io
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import kit

BASELINE = kit.HERE.parent
FENCE = re.compile(r"^\s{0,3}(```|~~~)")
HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$")
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")


def visible_lines(text: str):
    """围栏代码块之外、去掉行内代码的正文行。"""
    fence = False
    for line in text.splitlines():
        if FENCE.match(line):
            fence = not fence
            continue
        if not fence:
            yield re.sub(r"`[^`\n]*`", "", line)


def anchors_of(path: Path) -> set[str]:
    """GitHub 的标题锚点：小写，去掉字母、数字、下划线、连字符与空格之外的字符，空格换成连字符。"""
    return {
        re.sub(r"[^\w\- ]", "", m[1].lower()).replace(" ", "-")
        for line in visible_lines(path.read_text(encoding="utf-8"))
        if (m := HEADING.match(line))
    }


def broken_links(docs: list[Path], root: Path) -> list[str]:
    broken = []
    for doc in docs:
        for line in visible_lines(doc.read_text(encoding="utf-8")):
            for target in LINK.findall(line):
                if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                    continue
                location, _, anchor = target.partition("#")
                file = (
                    doc
                    if not location
                    else Path(os.path.normpath(doc.parent / location))
                )
                where = f"{doc.relative_to(root)} → {target}"
                if not file.exists():
                    broken.append(where)
                elif anchor and file.suffix == ".md" and anchor not in anchors_of(file):
                    broken.append(where + "（锚点）")
    return broken


def snapshot_baseline(directory: Path) -> Path:
    """把当前基线工作树（含未提交改动）做成一个本地仓，供目标工程以子模块引入。"""
    origin = directory / "engineering-baseline"
    shutil.copytree(
        BASELINE,
        origin,
        ignore=shutil.ignore_patterns(".git", "__pycache__", ".ruff_cache"),
    )
    for args in (
        ["init", "-q", "-b", "master"],
        ["add", "-A"],
        ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "snapshot"],
    ):
        subprocess.run(
            ["git", "-C", str(origin), *args], check=True, capture_output=True
        )
    return origin


PROJECT_GIT = """#!/usr/bin/env bash
set -euo pipefail

commit_if_needed() {
  local repo_dir="$1"
  local commit_file="$repo_dir/commit_message.txt"
  run_cmd git -C "$repo_dir" add -A
  run_cmd git -C "$repo_dir" commit -F "$commit_file"
}
"""


README = """# Demo

演示工程。

## 版权

版权所有 © 2026 Example Co. Ltd.。保留所有权利。

本仓库为 Example Co. Ltd. 的专有资料，未经书面许可不得复制、分发或使用。
"""
README_EN = """# Demo

A demo.

## Copyright

Copyright © 2026 Example Co. Ltd. All rights reserved.

This repository is proprietary to Example Co. Ltd. No part of it may be copied, distributed, or used without prior written permission.
"""
STANDARD = """# 页面规范

本规范规定页面的设计资源。

本规范的用词按[规范编写规范](baseline/authoring.md#5-用词)理解。

## 1 设计资源

- 颜色应使用 sRGB。

## 2 验证

- 人工核对。
"""


def quiet(func, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = func(*args, **kwargs)
    return code, out.getvalue()


class RenderTest(unittest.TestCase):
    def test_conditionals_nest_and_values_substitute(self) -> None:
        text = "{{#if a}}A{{#if b}}B{{/if}}{{#unless b}}!B{{/unless}}{{/if}}-{{name}}"
        self.assertEqual(
            kit.render(text, {"a": True, "b": False, "name": "x"}), "A!B-x"
        )
        self.assertEqual(kit.render(text, {"a": False, "b": True, "name": "x"}), "-x")

    def test_missing_value_is_an_error(self) -> None:
        with self.assertRaises(kit.KitError):
            kit.render("{{nope}}", {})


class KitTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.origin_dir = tempfile.TemporaryDirectory()
        cls.origin = snapshot_baseline(Path(cls.origin_dir.name).resolve())

    @classmethod
    def tearDownClass(cls) -> None:
        cls.origin_dir.cleanup()

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.target = Path(self.temp.name).resolve() / "app"
        self.target.mkdir()
        self.git("init", "-q")
        self.write("lib/main.dart", "void main() {}\n")
        self.write("tool/run.sh", "#!/bin/bash\necho hi\n")
        self.write("tool/report.py", "print(1)\n")
        self.write("AGENTS.md", "# AGENTS\n\n## 协作边界\n\n- 中文\n")
        self.commit()
        self.git(
            "-c",
            "protocol.file.allow=always",
            "submodule",
            "add",
            "-q",
            str(self.origin),
            "docs/standards/baseline",
        )
        self.commit()
        code, _ = quiet(kit.cmd_init, self.target, "Demo", "docs/standards")
        self.assertEqual(code, 0)
        self.assertIn(
            f'copyright_year = "{kit.datetime.date.today().year}"',
            self.read(kit.MANIFEST),
        )
        self.set_readme(
            'copyright_holder = "Example Co. Ltd."\ncopyright_year = "2026"'
        )
        self.write("README.md", README)
        code, out = quiet(kit.cmd_apply, self.target, False)
        self.assertEqual(code, 0, out)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(self.target), *args],
            capture_output=True,
            text=True,
            check=True,
        ).stdout

    def write(self, path: str, text: str) -> None:
        file = self.target / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")

    def read(self, path: str) -> str:
        return (self.target / path).read_text(encoding="utf-8")

    def set_readme(self, fields: str) -> None:
        """把参数清单的 [readme] 段换成给定的字段。"""
        manifest = self.read(kit.MANIFEST)
        head, _, rest = manifest.partition("[readme]\n")
        tail = (
            rest[rest.find("\n#", rest.find("feedback")) :]
            if "feedback" in rest
            else ""
        )
        self.write(kit.MANIFEST, f"{head}[readme]\n{fields}\n{tail}")

    def commit(self) -> None:
        self.git("add", "-A")
        self.git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x")

    def test_init_uses_submodule_and_generates_language_specific_files(self) -> None:
        lock = self.read(kit.LOCK)
        self.assertNotIn("docs/standards/baseline/", lock)
        head = self.git("-C", "docs/standards/baseline", "rev-parse", "HEAD").strip()
        self.assertIn(head, lock)
        for path in (
            "docs/standards/baseline_adoption.md",
            "tool/code_style.sh",
            "ruff.toml",
            ".shellcheckrc",
        ):
            self.assertTrue((self.target / path).is_file(), path)
        self.assertFalse((self.target / ".swift-format").exists())
        adoption = self.read("docs/standards/baseline_adoption.md")
        self.assertIn("`ruff.toml` 把 `target-version` 设为 `py39`", adoption)
        self.assertIn("Dart 用 `dart analyze --fatal-infos` 分析整个工程", adoption)
        self.assertNotIn("swift-format", adoption)
        editorconfig = self.read(".editorconfig")
        self.assertTrue(editorconfig.startswith(f"# {kit.GENERATED_HEADER}\n"))
        self.assertIn("[*.{pbxproj,plist,entitlements}]", editorconfig)
        self.assertIn("engineering-kit:begin", self.read("AGENTS.md"))
        self.assertTrue((self.target / "tool/code_style.sh").stat().st_mode & 0o111)
        code, out = quiet(kit.cmd_check, self.target, False)
        self.assertEqual(code, 0, out)

    @unittest.skipUnless(
        shutil.which("shfmt") and shutil.which("shellcheck"), "需要 shfmt 与 shellcheck"
    )
    def test_generated_scripts_pass_shell_style(self) -> None:
        self.write("project_git.sh", PROJECT_GIT)
        # 已被内置跳过规则覆盖的目录不应再生成重复的 case 分支（ShellCheck SC2221／SC2222）。
        self.write(
            kit.MANIFEST,
            self.read(kit.MANIFEST).replace(
                "skip = []", 'skip = ["lib/generated/", "generated/", "assets/gen/"]'
            ),
        )
        quiet(kit.cmd_apply, self.target, False)
        self.assertIn("    assets/gen/*) return 0 ;;", self.read("tool/code_style.sh"))
        for path in ("tool/code_style.sh", "project_git.sh"):
            for command in (
                ["shfmt", "-d", path],
                ["shellcheck", "-S", "warning", path],
            ):
                result = subprocess.run(
                    command,
                    cwd=self.target,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(
                    result.returncode,
                    0,
                    f"{' '.join(command)}\n{result.stdout}{result.stderr}",
                )

    def test_local_change_is_protected_until_force(self) -> None:
        path = "docs/standards/baseline_adoption.md"
        self.write(path, self.read(path) + "\n本地改动\n")
        code, out = quiet(kit.cmd_apply, self.target, False)
        self.assertEqual(code, 1)
        self.assertIn("conflict", out)
        self.assertIn("本地改动", self.read(path))
        code, out = quiet(kit.cmd_check, self.target, False)
        self.assertEqual(code, 1)
        self.assertIn("本仓改过", out)
        code, _ = quiet(kit.cmd_apply, self.target, True)
        self.assertEqual(code, 0)
        self.assertNotIn("本地改动", self.read(path))

    def test_parameter_change_updates_unmodified_files(self) -> None:
        manifest = self.read(kit.MANIFEST).replace(
            'python_target = "py39"', 'python_target = "py311"'
        )
        self.write(kit.MANIFEST, manifest)
        code, out = quiet(kit.cmd_check, self.target, False)
        self.assertIn("模板已更新", out)
        code, out = quiet(kit.cmd_apply, self.target, False)
        self.assertEqual(code, 0, out)
        self.assertIn('target-version = "py311"', self.read("ruff.toml"))

    def test_removed_language_removes_its_unmodified_config(self) -> None:
        (self.target / "tool/report.py").unlink()
        code, out = quiet(kit.cmd_apply, self.target, False)
        self.assertEqual(code, 0, out)
        self.assertFalse((self.target / "ruff.toml").exists())
        self.assertIn("removed", out)

    def test_managed_blocks_keep_surrounding_text(self) -> None:
        self.write(
            "AGENTS.md",
            self.read("AGENTS.md").replace("- 中文", "- 中文\n- 本地新增条目"),
        )
        code, _ = quiet(kit.cmd_apply, self.target, False)
        self.assertEqual(code, 0)
        text = self.read("AGENTS.md")
        self.assertIn("本地新增条目", text)
        self.assertEqual(text.count("engineering-kit:begin"), 1)

    def test_project_git_gate_is_inserted_once(self) -> None:
        self.write("project_git.sh", PROJECT_GIT)
        for _ in range(2):
            code, out = quiet(kit.cmd_apply, self.target, False)
            self.assertEqual(code, 0, out)
        text = self.read("project_git.sh")
        self.assertEqual(text.count("check_staged_code_style() {"), 1)
        self.assertEqual(
            text.count(
                '  check_staged_code_style "$repo_dir" "$repo_name"\n  run_cmd git -C'
            ),
            1,
        )
        self.assertLess(
            text.index("check_staged_code_style() {"),
            text.index("commit_if_needed() {"),
        )
        self.assertIn("project_git.sh push", self.read("AGENTS.md"))

    def test_agents_ownership_rows_render_titled_links(self) -> None:
        manifest = self.read(kit.MANIFEST) + (
            '\n[[agents_ownership]]\ncontent = "页面与安全区"\n'
            'links = [["页面规范", "docs/ui.md"], ["本地化", "docs/l10n.md"]]\nnote = "历史证据留在问题记录"\n'
        )
        self.write(kit.MANIFEST, manifest)
        code, out = quiet(kit.cmd_apply, self.target, False)
        self.assertEqual(code, 0, out)
        self.assertIn(
            "| 页面与安全区 | [页面规范](../ui.md)、[本地化](../l10n.md)；历史证据留在问题记录 |",
            self.read("docs/standards/baseline_adoption.md"),
        )
        self.write(kit.MANIFEST, manifest.replace("links = ", "location = "))
        with self.assertRaises(kit.KitError):
            kit.managed_items(self.target, kit.Manifest.load(self.target))

    def test_missing_submodule_explains_how_to_add_it(self) -> None:
        self.git("submodule", "deinit", "-q", "-f", "docs/standards/baseline")
        self.git("rm", "-q", "-f", "docs/standards/baseline")
        with self.assertRaisesRegex(kit.KitError, "git submodule add"):
            kit.managed_items(self.target, kit.Manifest.load(self.target))

    def test_check_requires_baseline_submodule(self) -> None:
        code, out = quiet(kit.cmd_check, self.target, False)
        self.assertEqual(code, 0, out)
        self.assertIn("ok      基线以子模块接入 docs/standards/baseline", out)
        self.git(
            "config",
            "-f",
            ".gitmodules",
            "submodule.docs/standards/baseline.url",
            "https://example.com/other.git",
        )
        code, out = quiet(kit.cmd_check, self.target, False)
        self.assertEqual(code, 1)
        self.assertIn("failed  基线以子模块接入", out)

    def test_copied_baseline_from_old_lock_is_dropped_not_deleted(self) -> None:
        """第 2 版套件把基线复制进规范目录；改用子模块后，旧锁里的这些条目只去掉，不删子模块里的文件。"""
        path = "docs/standards/baseline/naming.md"
        lock = kit.json.loads(self.read(kit.LOCK))
        lock["files"][path] = kit.sha(self.read(path))
        self.write(kit.LOCK, kit.json.dumps(lock))
        code, out = quiet(kit.cmd_apply, self.target, False)
        self.assertEqual(code, 0, out)
        self.assertTrue((self.target / path).is_file())
        self.assertNotIn(path, self.read(kit.LOCK))

    def test_naming_switch_renames_adoption_and_removes_old_copy(self) -> None:
        self.write(
            kit.MANIFEST,
            self.read(kit.MANIFEST).replace(
                'doc_naming = "snake"', 'doc_naming = "kebab"'
            ),
        )
        code, out = quiet(kit.cmd_apply, self.target, False)
        self.assertEqual(code, 0, out)
        self.assertFalse((self.target / "docs/standards/baseline_adoption.md").exists())
        self.assertIn(
            "NNNN-<主题>.md", self.read("docs/standards/baseline-adoption.md")
        )
        self.assertIn("(baseline-adoption.md)", self.read("docs/standards/README.md"))

    def test_version_one_manifest_explains_upgrade(self) -> None:
        self.write(
            kit.MANIFEST, self.read(kit.MANIFEST).replace("version = 2", "version = 1")
        )
        with self.assertRaisesRegex(kit.KitError, "readme_standard"):
            kit.Manifest.load(self.target)

    def test_generated_links_and_anchors_resolve(self) -> None:
        """基线换章节或改名时，落地规范与托管段里的链接要跟着改，否则这里失败。"""
        self.write("docs/decisions/.keep", "")
        self.write("docs/features/.keep", "")
        self.write("docs/issues/.keep", "")
        docs = [
            self.target / "AGENTS.md",
            *sorted((self.target / "docs/standards").glob("*.md")),
        ]
        self.assertEqual(broken_links(docs, self.target), [])

    def test_check_reports_claude_files_and_personal_settings(self) -> None:
        self.write("CLAUDE.md", "@AGENTS.md\n")
        self.write(".claude/settings.local.json", "{}\n")
        self.git("add", "-f", "CLAUDE.md", ".claude/settings.local.json")
        code, out = quiet(kit.cmd_check, self.target, False)
        self.assertEqual(code, 1)
        self.assertIn("failed  没有 CLAUDE 系列文件", out)
        self.assertIn("failed  .claude/settings.local.json 未入库", out)

    def test_readme_copyright_renders_into_adoption_and_is_checked(self) -> None:
        adoption = self.read("docs/standards/baseline_adoption.md")
        self.assertIn("权利人是 Example Co. Ltd.；本仓为专有资料", adoption)
        self.assertIn("版权所有 © 2026 Example Co. Ltd.。保留所有权利。", adoption)
        self.assertIn("README 不设“支持与反馈”节", adoption)
        self.set_readme(
            'copyright_holder = "Example Co. Ltd."\ncopyright_year = "2026"\n'
            'translations = ["en"]\nfeedback = "https://example.com/issues"'
        )
        quiet(kit.cmd_apply, self.target, False)
        adoption = self.read("docs/standards/baseline_adoption.md")
        self.assertIn(
            "Copyright © 2026 Example Co. Ltd. All rights reserved.", adoption
        )
        self.assertIn("proprietary to Example Co. Ltd. No part", adoption)
        self.assertIn("入口是 https://example.com/issues", adoption)
        code, out = quiet(kit.cmd_check, self.target, False)
        self.assertEqual(code, 1)
        self.assertIn("- 缺少 README.en.md", out)
        self.write("README.en.md", README_EN)
        code, out = quiet(kit.cmd_check, self.target, False)
        self.assertEqual(code, 0, out)
        self.write("README.md", README + "\n## 开发\n\n略\n")
        code, out = quiet(kit.cmd_check, self.target, False)
        self.assertIn("README.md：最后一节应是“## 版权”", out)
        self.write("README.md", README.replace("保留所有权利", "保留权利"))
        code, out = quiet(kit.cmd_check, self.target, False)
        self.assertIn("README.md：版权节应逐字采用", out)

    def test_license_and_missing_holder(self) -> None:
        self.set_readme(
            'copyright_holder = "Example LLC"\ncopyright_year = "2026–2028"\nlicense = "MIT"'
        )
        quiet(kit.cmd_apply, self.target, False)
        self.assertIn(
            "版权所有 © 2026–2028 Example LLC。以 [MIT 许可](LICENSE)发布。",
            self.read("docs/standards/baseline_adoption.md"),
        )
        self.set_readme('copyright_holder = ""')
        quiet(kit.cmd_apply, self.target, False)
        self.assertIn(
            "权利人尚未确定", self.read("docs/standards/baseline_adoption.md")
        )
        code, out = quiet(kit.cmd_check, self.target, False)
        self.assertEqual(code, 1)
        self.assertIn("没有填写 copyright_holder", out)

    def test_invalid_readme_parameters_are_errors(self) -> None:
        for fields, message in (
            ('copyright_holder = "X"\ncopyright_year = ""', "copyright_year"),
            ('translations = ["english"]', "BCP 47"),
            ('translations = "en"', "应为列表"),
            ('owner = "X"', "未知参数"),
        ):
            self.set_readme(fields)
            with self.assertRaisesRegex(kit.KitError, message):
                kit.Manifest.load(self.target)

    def test_standards_skeleton_is_checked(self) -> None:
        self.write(
            "docs/standards/ui_conventions.md",
            "# 页面\n\n## 设计资源\n\n- 颜色必须用 sRGB，“禁止”写在引号里不算。\n\n#### 细节\n",
        )
        code, out = quiet(kit.cmd_check, self.target, False)
        self.assertEqual(code, 1)
        for issue in (
            "ui_conventions.md：文件名不应带类型后缀",
            "ui_conventions.md：标题应写作“# <主题>规范”",
            "ui_conventions.md：缺少用词说明",
            "ui_conventions.md：第 3 行：章标题应写作“## 1 标题”",
            "ui_conventions.md：第 5 行：用“应／不应”代替“必须”",
            "ui_conventions.md：第 7 行：标题最多用到三级",
            "ui_conventions.md：缺少“验证”章",
            "ui_conventions.md：规范索引 docs/standards/README.md 没有列出",
        ):
            self.assertIn(issue, out)
        self.assertNotIn("代替“禁止”", out)
        (self.target / "docs/standards/ui_conventions.md").unlink()
        self.write("docs/standards/ui.md", STANDARD)
        self.write(
            "docs/standards/ui/template.md", "# 模板\n"
        )  # 与正文同名的资源目录不算规范
        self.write(
            "docs/standards/README.md",
            "# 规范\n\n- [页面规范](ui.md)\n\n" + self.read("docs/standards/README.md"),
        )
        code, out = quiet(kit.cmd_check, self.target, False)
        self.assertEqual(code, 0, out)

    @unittest.skipUnless(
        shutil.which("ruff") and shutil.which("shfmt"), "需要 ruff 与 shfmt"
    )
    def test_format_commit_contains_only_formatting(self) -> None:
        (self.target / "lib/main.dart").unlink()  # 不依赖 Flutter SDK
        self.write("tool/report.py", "x=[1,2]\n")
        self.commit()
        self.write(
            "tool/wip.sh", "#!/bin/bash\nif true;then echo wip;fi\n"
        )  # 他人未提交的改动，不应进入格式化提交
        code, out = quiet(kit.cmd_format_commit, self.target)
        self.assertEqual(code, 0, out)
        self.assertEqual(
            self.git("show", "--name-only", "--format=", "HEAD").split(),
            ["tool/report.py"],
        )
        self.assertEqual(self.read("tool/report.py"), "x = [1, 2]\n")
        self.assertIn("if true;then", self.read("tool/wip.sh"))
        head = self.git("rev-parse", "HEAD").strip()
        self.assertIn(head, self.read(".git-blame-ignore-revs"))


class BaselineTest(unittest.TestCase):
    def test_documents_link_only_inside_the_repo(self) -> None:
        """采用工程里本仓是一个子模块，文档的相对链接不能指向本仓之外。"""
        root = BASELINE.resolve()
        # 模板里的链接含占位符，由生成文档的链接核对负责。
        docs = sorted(p for p in root.rglob("*.md") if "templates" not in p.parts)
        self.assertEqual(broken_links(docs, root), [])
        outside = []
        for doc in docs:
            for line in visible_lines(doc.read_text(encoding="utf-8")):
                for target in LINK.findall(line):
                    location = target.partition("#")[0]
                    if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target) or not location:
                        continue
                    resolved = Path(os.path.normpath(doc.parent / location))
                    if not resolved.is_relative_to(root):
                        outside.append(f"{doc.relative_to(root)} → {target}")
        self.assertEqual(outside, [])

    def test_no_names_differ_only_by_case(self) -> None:
        """不区分大小写的文件系统上，只差大小写的两个文件会互相覆盖（如 AGENTS.md 与 agents.md）。"""
        seen: dict[str, str] = {}
        clashes = []
        for path in sorted(BASELINE.rglob("*")):
            if ".git" in path.parts or "__pycache__" in path.parts:
                continue
            key = str(path.relative_to(BASELINE)).lower()
            if key in seen:
                clashes.append(f"{seen[key]} ↔ {path.relative_to(BASELINE)}")
            seen[key] = str(path.relative_to(BASELINE))
        self.assertEqual(clashes, [])

    def test_standards_follow_the_skeleton_the_kit_checks(self) -> None:
        """套件替采用工程核对的规范骨架，基线自己的规范也应满足；规范编写规范本身就是用词的出处。"""
        issues = [
            f"{doc.name}：{issue}"
            for doc in sorted(BASELINE.glob("*.md"))
            if doc.name not in ("README.md", "AGENTS.md")
            for issue in kit.skeleton_issues(
                doc.read_text(encoding="utf-8"), terms=doc.name != "authoring.md"
            )
        ]
        self.assertEqual(issues, [])

    def test_index_lists_every_standard(self) -> None:
        index = (BASELINE / "README.md").read_text(encoding="utf-8")
        missing = [
            doc.name
            for doc in BASELINE.glob("*.md")
            if doc.name not in ("README.md", "AGENTS.md")
            and f"]({doc.name})" not in index
        ]
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
