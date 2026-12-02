# AGENTS 维护规范

本规范规定 `AGENTS.md` 的内容、写法、体积与维护方式，以及 Claude Code、Codex 读取它和项目 Skill 的方式，适用于工程中的全部 Agent 指令文件与 `.agents/skills/`、`.claude/` 目录。不包含：编程语言与工程约定的正文，见工程的规范索引；内容归属表中各类内容的具体位置与检查入口，由工程的[落地约定](README.md#落地约定)写明。

本规范的用词按[规范编写规范](authoring.md#5-用词)理解。

## 1 唯一指令源

- 仓根 `AGENTS.md` 应是 Codex 与 Claude Code 共用的唯一指令源。
- 不应新增 `CLAUDE.md`、`CLAUDE.local.md` 或 `.claude/CLAUDE.md`，原因是任一存在时 Claude Code 默认只读 CLAUDE 系列文件，不再读取 `AGENTS.md`。
- 应使用 Claude Code v2.1.281 或更高版本：v2.1.277 起原生读取 `AGENTS.md`，v2.1.281 起经 Bedrock、Vertex AI、LLM 网关和关闭遥测的会话也能读取。版本不够时应升级，不为旧版本新增 CLAUDE 系列文件。
- 个人偏好应写在 `~/.claude/CLAUDE.md`，它与 `AGENTS.md` 一起加载。
- 项目级 Claude Code 设置只放 `.claude/settings.json`；个人设置 `.claude/settings.local.json` 不应提交。
- 不应用 `/init`、`/import` 生成或改写项目指令，原因是两者会生成 `CLAUDE.md`，形成第二份事实源。
- 子模块、第三方与参考目录中的 `AGENTS.md`、`CLAUDE.md` 只作资料，不作为本仓规则。
- 其他 Agent 工具的专属指令文件不建，同一份规则不维护多个副本。

## 2 内容与写法

### 2.1 内容归属

仓根 `AGENTS.md` 只承载跨任务的协作边界和带触发条件的导航，其余内容放在各自正文：

| 内容 | 维护位置 |
| --- | --- |
| 协作边界、授权、只读资料源、任务路由 | 仓根 `AGENTS.md` |
| 编程语言、工程约定与提交记录 | 规范索引中的对应规范 |
| 代码格式与 lint | [代码风格规范](code-style.md)与工程的统一入口 |
| 有明确触发条件的重复操作流程 | `.agents/skills/` 中的 Skill（见第 3 章） |
| 依赖、版本、构建值与协议解析 | 配置、源码、构建脚本及相关测试；AGENTS 不复制数值快照 |
| 子目录的真实差异 | 该子目录的 `AGENTS.md`（见第 4 章） |

工程可在落地约定中为本表追加条目。新增条款前应判断它是否需要在所有任务中常驻：只影响某类修改的内容放回对应正文，在 AGENTS 写“何时读、去哪里读”。已有主题宜合并，同一规则只在一处维护。由脚本生成或同步的段落用标记包住，段内不手改。

### 2.2 写法

- 只写读代码找不到、或每次都要重新挖掘的约束与入口；依赖清单和架构概述不写进 AGENTS。
- 协作、边界与授权相关的条款放在前面，导航放在后面，原因是靠后的内容在合并截断时最先丢失。
- 用平实的陈述句，不用 IMPORTANT、全大写等强调，以免 Agent 过度套用规则。
- 引用文档时应写明读取时机与用途。
- 不应写 `@` 导入，原因是 Claude Code 会在启动时展开全文，Codex 只读原文，两边上下文不一致。
- 不复述检查入口与构建脚本已执行的规则。
- 不能有例外的约束应交给脚本、检查入口、权限规则或 hook，原因是指令文件只是上下文，不保证被执行。

## 3 Skill

- `.agents/skills/` 是项目 Skill 的唯一源，每个 Skill 一个目录，入口文件为 `SKILL.md`；Codex 从仓库根直接读取它。
- `.claude/skills/` 中的每一项应是指向 `../../.agents/skills/<名>` 的相对软链，供 Claude Code 读取；新增、改名或删除 Skill 时同批增删软链。
- Skill 不应安装或手写到 `~/.codex/skills`，原因是 Codex 已把该位置标为弃用，仓内目录可直接读取。
- Skill 内的脚本应按自身位置定位工程根，移动 Skill 目录时同批核对。
- `.agents/` 下除 `skills/` 外不放 Markdown 规则文件，原因是两种工具都不加载它们。

## 4 体积与层级

- 仓根 `AGENTS.md` 应不超过 12 KiB（12288 个 UTF-8 字节）且不超过 200 行；子目录 `AGENTS.md` 应不超过 8 KiB。
- 从仓根到任一子目录的指令文件合计应不超过 16 KiB，为 Codex 默认 32 KiB 的合并上限留出余量。
- 只有子目录存在真实不同的协作边界时，才增设局部 `AGENTS.md`；普通目录继承上级。
- 删除根条款前，应确认有效要求已在目标正文承接，并调整导航与双向引用。

## 5 验证

- 静态检查：工程约定的检查入口核对仓根与子目录 `AGENTS.md` 的体积、行数与指令链合计，不存在 CLAUDE 系列文件，`.claude/settings.local.json` 未入库，每个 Skill 都有对应的相对软链。它只证明静态一致，不证明 Agent 实际选读或业务行为。
- Claude Code 实际加载：在仓库根启动会话，应看到 `no CLAUDE.md found; AGENTS.md loaded`，`/memory` 列出 `AGENTS.md`，`/skills` 列出项目 Skill；修改指令后可运行 `/doctor prompt-audit` 检查过时或互相矛盾的写法。
- 内容是否符合第 2 章的归属与写法：修改时人工核对。

## 6 依据

以下资料于 2026-11-04 核对：

- Claude Code：[How Claude remembers your project](https://code.claude.com/docs/en/memory)（AGENTS.md 的读取条件、`/config` 的 Project instructions、`~/.claude/CLAUDE.md`）、[Best practices](https://code.claude.com/docs/en/best-practices)、[Extend Claude with skills](https://code.claude.com/docs/en/skills)、[Changelog](https://code.claude.com/docs/en/changelog)（v2.1.277、v2.1.281）。
- [AGENTS.md](https://agents.md/)：开放格式，离被编辑文件最近的 `AGENTS.md` 优先。
- Codex：[Build skills](https://learn.chatgpt.com/docs/build-skills)（仓库 `.agents/skills/`；`$CODEX_HOME/skills` 为兼容保留的弃用位置）；[openai/codex](https://github.com/openai/codex) 的 `project_doc_max_bytes` 默认 32 KiB。
- [Agent Skills 规范](https://agentskills.io/specification)：Skill 目录与 `SKILL.md` 入口。
