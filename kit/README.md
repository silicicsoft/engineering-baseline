# 工程基线套件

在以 git 子模块引入[工程基线](../README.md)的工程里，按参数生成该工程的基线落地规范、仓根的格式化与 lint 配置、统一入口 `tool/code_style.sh` 和提交前门禁，并把落地程度量化成检查项。规范不复制进工程，工程直接链接子模块里的规范；生成的文件提交进工程，同事与构建机不需要安装套件。

## 用法

基线子模块固定放在工程规范目录下的 `baseline/`，套件从这里运行；不是从工程钉住的子模块运行时，套件拒绝执行，以免生成内容与钉住的基线版本不一致。接入与升级步骤见[基线 README](../README.md#在其他工程中使用)。

```bash
python3 <规范目录>/baseline/kit/kit.py init --target . --product "<产品名>"   # 写出参数清单并生成
python3 <规范目录>/baseline/kit/kit.py apply --target . [--force]             # 按参数重新生成
python3 <规范目录>/baseline/kit/kit.py check --target . [--run]               # 核对并打分
python3 <规范目录>/baseline/kit/kit.py format-commit --target .               # 只含格式化的本地提交
```

需要 Python 3.11 或更高版本（读参数清单用到标准库 `tomllib`）。`tool/code_style.sh` 按语言调用 `dart`／`flutter`、ktfmt、swift-format（随 Xcode）、Ruff、shfmt 与 ShellCheck，缺少时给出安装提示。

## 参数清单

工程根的 `engineering-kit.toml`，字段与缺省值见 [templates/manifest.toml](templates/manifest.toml)：产品名、规范目录、本仓文档的文件名风格（`snake` 或 `kebab`）、Flutter SDK 目录、Python 最低版本、额外跳过的生成目录、各类文档的目录、工程自己的文档管理约定、AGENTS 内容归属表追加的条目，以及 `[readme]` 段的版权权利人、首次发布年份、许可、译文与反馈入口。语言（Dart、Kotlin、Swift、Python、Shell）与子模块自动探测，不写进清单。

## 生成内容

| 内容 | 位置 | 条件 |
| --- | --- | --- |
| 基线落地规范：文档目录与文件名、代码风格的入口与门禁、AGENTS 内容归属、README 的译文与版权节 | 规范目录的 `baseline_adoption.md`（`kebab` 时为 `baseline-adoption.md`） | 总是；只写探测到的语言 |
| 统一入口 | `tool/code_style.sh` | 总是 |
| 格式化与 lint 配置 | `.editorconfig`、`.swift-format`、`ruff.toml`、`.shellcheckrc` | 后三个按语言；取基线 `configs/` 换掉首行说明，`.editorconfig` 另追加 Gradle 与 Xcode 文件的缩进 |
| “工程规范”托管段 | 根 `AGENTS.md` | 总是；没有 `AGENTS.md` 时新建 |
| “工程基线”托管段，清单取自基线索引 | 规范目录的 `README.md` | 总是 |
| 个人设置忽略 | `.gitignore` 托管段 | 总是 |
| 提交前门禁 | `project_git.sh` 的托管段与调用行 | 工程有 `project_git.sh` 时 |

托管段用 `engineering-kit:begin`／`engineering-kit:end` 标记，段外内容归工程自己。整份生成的文件首行注明来源。

## 升级与本地改动

`engineering-kit.lock` 记录钉住的基线提交和每份托管内容的 SHA-256。`apply` 时：内容已与模板一致则跳过；仍是上次生成的样子则按新模板覆盖；本仓改过则报 `conflict` 不覆盖，`--force` 才覆盖。因参数、语言或基线变化不再生成的整份文件，未改过时删除。

## 落地打分

`check` 逐项核对并输出 `score 通过数/总数`：基线以子模块接入规范目录的 `baseline/`；每份托管内容与模板一致；规范目录下本仓的规范（索引与落地规范除外）符合[规范编写规范](../authoring.md)的文件名、标题、章节编号、用词说明、替代用词与“验证”章，并列入规范索引；`README.md` 与各译文的最后一节是与落地规范一致的版权节；没有 CLAUDE 系列文件；`AGENTS.md` 不超过 12 KiB 与 200 行；`.claude/settings.local.json` 未入库；每个 Skill 都有 `.claude/skills` 相对软链；`.git-blame-ignore-revs` 里的提交都存在；加 `--run` 时 `tool/code_style.sh check` 通过。

## 维护

- 套件自己的模板只有落地规范、统一入口、托管段与 `ruff.toml`；规范正文与配置都取基线本身，不裁剪、不复述。
- 落地规范与托管段链接基线的章节锚点；基线换章节或改名时，回归里的链接核对会失败，按提示同批改模板。
- 回归：`python3 kit/test_kit.py`（在本仓根执行）。

## 不做的事

格式化与可自动修复的 lint 之外的整改（如分析器的手工修复）、涉及运行行为的判断，以及发布与提交，都由人或 Agent 按规范完成；套件只生成可以模板化的部分，并把结果量化成检查项。
