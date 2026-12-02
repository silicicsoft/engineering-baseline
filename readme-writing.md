# README 写作规范

本规范规定 README 的版式、章节、架构图与中英切换，适用于工程中全部仓库与子工程的 README，新建或修改 README 时读取。不包含：版权节的权利人与固定写法、是否提供译文、反馈入口，由工程的[落地约定](README.md#落地约定)写明；技术域规范里的 README 最低要求另行适用。

本规范的用词按[规范编写规范](authoring.md#5-用词)理解。

## 1 目标与原则

README 是仓库的门面和导航，不是全部文档。读者打开后应在 30 秒内知道：它是什么、给谁用、现在什么状态、怎么开始、详细资料在哪。

- **漏斗顺序。** 越靠前越通用：定位与状态 → 效果 → 快速开始 → 用法 → 架构 → 开发 → 版权。读得越深的人越少，细节放后面。
- **入口而非全集。** 教程、操作指南、参考资料、设计原理写在 `docs/` 或技术域规定的位置，README 只给摘要和链接；同一事实只在一处正文维护。
- **短而完整。** 一般 80–250 行，5 分钟内读完；超过 300 行就把细节移到 `docs/`。不手写目录：GitHub 页面右上角的 Outline 按标题自动生成。
- **视觉克制。** 只有页头居中，正文左对齐。靠表格、列表、图和代码块组织信息，不靠颜色和字号；不用装饰性 Emoji、徽章墙、成串的分隔线和大段加粗。
- **与事实一致。** 命令、版本、平台、能力边界与代码和配置一致；只写实际验证过的结果。

## 2 版式

### 2.1 页头

页头自上而下：语言切换（有译文时）、图标（有产品图标时）、项目名、一句话定位、元信息行、快捷导航。

```markdown
<div align="right">

**简体中文** | [English](README.en.md)

</div>

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-dark.svg">
  <img src="docs/assets/logo-light.svg" alt="" width="88" height="88">
</picture>

# Example

汇总多台 Apple 设备诊断日志的 macOS 原生工具

macOS 15+ · Swift · Rust

[快速开始](#快速开始) · [架构](#架构) · [文档](#文档) · [反馈](#支持与反馈)

</div>
```

| 元素 | 要求 |
| --- | --- |
| 语言切换 | 右上角单独一行，规则见第 5 章 |
| 图标 | 可选。只用本产品自己的图标，显示宽高 64–96；深浅色不同时用 `<picture>` 切换；紧挨同名标题时 `alt=""` |
| 项目名 | 全文唯一的 H1，与产品名或仓库名一致 |
| 一句话定位 | 一行：是什么、给谁用。中文不超过 30 字，英文不超过 15 个词，不堆形容词 |
| 元信息行 | 可选。用 ` · ` 分隔 2–4 项长期不变的事实，如平台与最低版本、主要语言。不写版本号、构建号、进度这类会变的内容 |
| 快捷导航 | 可选。3–5 个入口，只链接实际存在的章节或页面 |

- `<div>` 里的 Markdown 前后应留空行，否则按原文显示。
- 不放徽章：第三方徽章服务读不到私有仓的状态，公开仓的徽章也容易过时，静态徽章只是装饰；元信息行已覆盖平台和语言。
- 不用第三方品牌 Logo 做装饰（技术栈图标墙、带 Logo 的徽章）。

### 2.2 标题与正文

- 只有一个 H1；章节用 H2，必要时 H3，不用 H4 及以下。README 的标题不编号、不加 Emoji、不以标点结尾；英文标题用 sentence case，只有首词和专有名词大写。
- 页头之后、第一个 H2 之前写首段：1–3 句，说清解决什么问题、怎么解决、和同类有什么不同。之后每段不超过 4 行，一段只讲一件事。
- 中文段落不在句中硬换行：GitHub 把换行渲染成空格，中文字之间会多出空隙。英文可以按需换行。
- 并列项用列表，“名称 + 说明”或多属性对比用表格，有先后的步骤用编号列表。功能列表每项以加粗短语开头，如 `- **本地优先**：……`。
- 表格不超过 5 列，单元格里不放长段落。目录结构用表格，不贴 `tree` 输出。
- 链接文字说明目标，不写“点击这里”“链接”。代码、命令、路径、配置键和环境变量用行内代码，界面上的文字用加粗。

### 2.3 代码块

- 围栏标注语言，如 `bash`、`swift`、`json`。
- 命令不带 `$` 提示符，整块可以直接复制；一行一条，结果写在行尾注释“预期：……”。
- 写清执行目录与前置条件。占位符用 `<尖括号>`，并在正文说明取值来源。删除、重置、发布这类有副作用的命令不放进快速开始。

### 2.4 提示块与折叠

- 提示块用 GitHub 原生语法 `> [!NOTE]`、`> [!TIP]`、`> [!IMPORTANT]`、`> [!WARNING]`、`> [!CAUTION]`。按 GitHub 文档的建议，全文不超过 2 个，也不要连着放。只用于读者需要知道的事：项目状态（开发中、停止维护、仅内部使用）、需先满足的前置条件、会丢数据的操作。
- 次要但较长的内容（某个平台的安装细节、完整参数表、常见问题）用 `<details>` 与 `<summary>` 折叠，两个标签之后各留一个空行。快速开始与版权不折叠。

### 2.5 图片与截图

- 图片放在仓内 `docs/assets/`（技术域另有规定的从其规定），文件名用 kebab-case。不引用外部图床或 GitHub 附件地址，让图片跟着代码版本走。
- 界面截图用 PNG，按 2 倍像素导出，用 `width` 控制显示宽度（主截图 720–960）；图标和示意图用 SVG；动图只演示短交互，10 秒、5 MB 以内。单张静态图不超过 1 MB。
- 界面产品在首段之后放 1 张主截图，更多截图移到 `docs/`。深浅色外观差异明显时用 `<picture>` 分别提供：

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/screenshot-dark.png">
  <img src="docs/assets/screenshot-light.png" alt="主窗口：左侧是设备列表，右侧是所选设备的日志" width="880">
</picture>
```

- 除页头图标外，每张图都写描述内容的 `alt`。关键信息不只放在图里，正文也要有文字。
- 截图用演示数据，不出现真实用户数据、凭据、内部主机名、IP 地址和私有仓名称。

### 2.6 中文排版

按[中文文案排版指北](https://github.com/sparanoid/chinese-copywriting-guidelines)：

- 中文与英文、数字之间加空格；数字与单位之间加空格，如 `10 Gbps`、`20 MB`，度数与百分比除外，如 `90°`、`15%`。
- 中文句子用全角标点，标点前后不加空格；引号用“”，括号用（）。英文句子与代码保持半角。
- 专有名词按官方大小写：GitHub、macOS、iOS、PostgreSQL、Next.js。首次出现的缩写给出全称或链接。

### 2.7 可用的 HTML

GitHub 会去掉 `style`、`class`、`<script>` 等属性和标签。只用 `<div align>`、`<picture>`／`<source>`／`<img>`、`<details>`／`<summary>`、`<br>`、`<kbd>`，其余一律写 Markdown。

## 3 章节

### 3.1 顺序与标题

按下表顺序组织，标题用表中写法，中英文一一对应。不适用的章节直接省略，不写空章节。专题章节（如“配置”“协议”“支持的设备”）放在“使用”与“架构”之间。

| 中文标题 | English | 内容 |
| --- | --- | --- |
| （页头与首段，无标题） | — | 定位、状态、主截图或演示 |
| 功能 | Features | 3–7 项实际能力与关键限制，不写没有依据的性能和成熟度承诺 |
| 快速开始 | Quick start | 环境要求、安装、最小运行步骤与预期结果；文档仓写阅读起点 |
| 使用 | Usage | 常用命令、配置与典型场景，细节链接到文档 |
| 架构 | Architecture | 1–2 张图加简短说明，见第 4 章 |
| 目录结构 | Repository layout | 一级目录与职责的表格 |
| 文档 | Documentation | 使用、接口、设计、部署等正文的链接；版本记录链接 Releases 或 CHANGELOG |
| 开发 | Development | 本地开发、检查与测试入口；内部发布流程不当作安装步骤 |
| 支持与反馈 | Support | 工程约定的反馈入口；待办登记在工程的事项跟踪系统，不另建副本 |
| 致谢 | Acknowledgements | 参考项目、依赖与第三方声明的链接 |
| 版权 | Copyright | 固定为最后一节，见 3.4 |

README 不维护阶段进度、完成清单和运行快照，这些属于事项跟踪系统或运行记录。

### 3.2 按仓库类型取舍

按读者需要归类，不按仓库元数据里登记的类型。● 应有　○ 按需　— 不需要

| 章节 | 产品与应用 | 服务 | SDK 与库 | 基础设施与工具 | 文档与职能仓 | 聚合与模板仓 |
| --- | --- | --- | --- | --- | --- | --- |
| 主截图或演示 | ● | — | ○ 代码示例 | ○ | — | — |
| 功能 | ● | ○ | ● | ○ | — | — |
| 快速开始 | ● | ● | ● | ● | ● 阅读起点 | ● 导航起点 |
| 使用 | ○ | ● 接口与配置 | ● | ● | — | — |
| 架构 | ● 上下文图 | ● 组件图 | ○ 分层图 | ● 部署拓扑图 | — | ○ 关系图 |
| 目录结构 | ○ | ○ | ○ | ○ | ● | ● 子项目表 |
| 开发 | ● | ● | ● | ● | — | ○ |
| 版权 | ● | ● | ● | ● | ● | ● |


### 3.3 内容与命令

- 命令来自本仓实际的脚本、配置和固定依赖，说明执行目录、前置条件和预期结果；未执行过的示例不写成已验证。
- 环境要求、版本、平台、安装入口和能力限制与实现一致；不用静态检查结果代替构建、鉴权或线上验收。
- 仓内文档和图片用相对路径，移动文件时同步改引用；不写本机绝对路径或临时输出。
- 稳定知识留在唯一正文，README 给短摘要和链接；不复制容易过时的完整配置。

### 3.4 版权节

- “版权”节固定为 README 最后一节；权利人、固定写法与是否附带 LICENSE 由工程约定。
- 权利人写法定名称，不翻译、不缩写。
- 年份写首次发布的年份，之后不必逐年更新；持续开发的项目可以写成区间，如 `2026–2028`。
- 第三方组件的版权和许可不写进 README 正文，放在 NOTICE、THIRD_PARTY_LICENSES 或 `third-party-notices/`，从“致谢”链接过去。
- 提到第三方产品时用官方名称，不把他人的 Logo 和商标当装饰。

## 4 架构与拓扑图

### 4.1 画什么

一张图回答一个问题。README 最多放 2 张，更细的图放到 `docs/architecture.md`，从 README 链接过去。

| 图 | 回答的问题 | 适用 | Mermaid 写法 |
| --- | --- | --- | --- |
| 系统上下文图 | 谁在用，它依赖哪些外部系统 | 产品与应用、服务 | `flowchart LR` |
| 组件图 | 由哪些能独立运行的部分组成，各用什么技术，怎么通信 | 服务、多端产品 | `flowchart LR` 加 `subgraph` |
| 部署拓扑图 | 跑在哪些主机或网络里，经过哪些入口和端口 | 基础设施、网络、需要部署的服务 | `flowchart LR` 加 `subgraph` |
| 分层图 | 自上而下分几层，每层依赖什么 | SDK 与库、固件 | `flowchart TB` |
| 时序图 | 一次关键交互的先后顺序，如登录、OTA、推送 | 协议与接入流程 | `sequenceDiagram` |
| 状态图 | 对象有哪些状态，怎么转换 | 任务、订单、设备生命周期 | `stateDiagram-v2` |

上下文图和组件图对应 C4 模型的前两层，变化慢，对大多数读者最有用。组件内部的类和代码结构变化快，不画进 README。

### 4.2 绘制规则

- 只用 Mermaid：GitHub 原生渲染，图跟代码一起评审。只用上表五种和 `erDiagram` 这些稳定类型；不用 `architecture-beta` 等 beta 类型，它们的语法可能不兼容地变更，GitHub 内置的 Mermaid 版本也不公开。
- 图前用一句话说明它回答什么问题；图后最多 3 条要点，写图里看不出的约束。
- 节点不超过 12 个，多了就拆图，或者上移一层抽象。
- 方向：调用链、数据流和部署拓扑从左到右（`LR`），只有分层图从上到下（`TB`）。带 `subgraph` 的图不用 `TB`：Mermaid 会让纵向连线穿过 `subgraph` 标题，把标题压住。
- 节点写“名称 + 技术”，如 `"auth-service<br>Go"`。人用 `([用户])`，数据库和存储用 `[(PostgreSQL)]`，本仓之外的系统用虚线框。
- 用 `subgraph` 表示边界：进程、主机、网络、信任域，标题写边界名。
- 连线标注协议或数据，如 `-->|HTTPS|`、`-->|MQTT over TLS|`。同步调用用实线 `-->`，异步消息和事件用虚线 `-.->`。
- 不设颜色、主题和 `%%{init}%%`：GitHub 按访问者的深浅色主题渲染 Mermaid，写死的颜色在另一种主题下会看不清。需要区分时只用形状、虚线和 `subgraph`；唯一允许的样式是只含 `stroke-dasharray` 的 `classDef`。
- 用 `accTitle` 和 `accDescr` 写图题和一句描述，供读屏软件使用。
- 不写 IP 地址、凭据和密钥；主机用设备清单里的逻辑名。
- 代码块语言写小写的 `mermaid`；标签含括号、冒号、引号时整体加双引号，如 `A["Gateway (Nginx)"]`。
- 组件、协议或部署方式变化时，在同一次提交里更新图。

### 4.3 示例

以下名称都是占位。系统上下文图：Example 由哪些部分组成，各自依赖什么。部署拓扑图与组件图在此基础上用 `subgraph` 画出主机、网络与信任域边界。

```mermaid
flowchart LR
  accTitle: Example 的组成
  accDescr: 用户使用 macOS 应用；应用经 Rust 核心调用 auth-service 登录、调用 share-service 生成分享链接，分享内容存入对象存储
  user([用户])
  app["Example<br>macOS · SwiftUI"]
  core["example-core<br>Rust"]
  auth["auth-service<br>登录"]
  share["share-service<br>分享 · Go"]
  store[("对象存储")]
  user --> app
  app -->|FFI| core
  core -->|HTTPS| auth
  core -->|HTTPS| share
  share -->|S3 API| store
  classDef external stroke-dasharray: 4 4
  class auth,store external
```

## 5 中英文切换

是否提供译文由工程约定。提供译文时，默认页与译文的命名见[命名规范](naming.md#2-路径)，切换与维护按本章。

### 5.1 切换写法

切换行放在文件最顶部、靠右。两页的语言顺序相同，默认页的语言在前；当前语言加粗、不加链接，其他语言用相对链接：

```markdown
<!-- 中文默认页 README.md -->
<div align="right">

**简体中文** | [English](README.en.md)

</div>

<!-- 英文译文 README.en.md -->
<div align="right">

[简体中文](README.md) | **English**

</div>
```

语言较多，或者每种语言还有其他文档时，可以用根目录 `README.md` 加 `docs/<locale>/README.md`；译文回到根 README 要向上两层，图片、许可证等链接也都按译文所在位置计算。

- 切换只靠文件链接，不用脚本或翻译服务。
- GitHub 首页按 `.github/`、根目录、`docs/` 的顺序选 README，不要在 `.github/` 里放 README，以免首页显示的不是预期文件。

### 5.2 双语维护

- 两版章节顺序相同，标题按 3.1 的对照表写，功能事实一致；表达可以本地化，命令、配置键、版本要求、支持平台和限制不应互相矛盾。
- 两版各有一份 Mermaid 图，节点 ID 和技术名称相同，只翻译说明文字；改图时两版一起改。
- 截图上的界面文字随语言明显不同时，分别提供 `screenshot-light.en.png` 这样带 locale 的文件，否则两版共用。
- 版权节两版都写，权利人与年份一致。
- 改动共同内容时同步改两版；译文暂时没跟上时，在译文顶部用 `> [!NOTE]` 说明，并链接到准确的版本。
- 英文按 [Google 开发者文档风格指南](https://developers.google.com/style/highlights)：第二人称、主动语态，一句不超过 26 个词。

## 6 验证

- [ ] 首屏（页头加首段）回答了：是什么、给谁用、什么状态、从哪开始。
- [ ] 快速开始的命令实际运行过，或写明了未验证的范围。
- [ ] 两种语言页面里的链接、锚点、图片都能打开，语言切换来回正确。
- [ ] 推送后在 GitHub 网页上分别用浅色和深色主题看过：页头居中、图片随主题切换、Mermaid 正常渲染。
- [ ] 版权节按 3.4 与工程约定的固定写法。
- [ ] 跑过工程约定的链接检查入口，仓内 Markdown 的链接与锚点有效。

检查结果只说明链接和内容核对过，不代表命令能跑通或线上可用；检查 README 时不执行发布、删除等有副作用的操作。

## 7 依据

- [GitHub：关于 README](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)：README 应回答的问题、Outline 自动目录、相对链接、首页 README 的选择顺序、超过 500 KiB 的内容会被截断。
- [GitHub：基本写作和格式语法](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#alerts)：提示块的五种类型，每篇一到两个、不连续放置。
- [GitHub：写作快速入门](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github)：用 `<picture>` 与 `prefers-color-scheme` 按深浅色切换图片。
- [GitHub：创建图表](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams)与[折叠区块](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/organizing-information-with-collapsed-sections)：Mermaid 渲染与 `<details>` 写法。
- [Mermaid：无障碍](https://mermaid.js.org/config/accessibility.html)：`accTitle`、`accDescr` 适用于所有图表类型。
- [Standard Readme 规范](https://github.com/RichardLitt/standard-readme/blob/main/spec.md)、[Art of README](https://github.com/hackergrrl/art-of-readme)：章节顺序与“漏斗”式组织。
- [Google 文档指南：README](https://google.github.io/styleguide/docguide/READMEs.html)、[Google 开发者文档风格指南](https://developers.google.com/style/highlights)：README 的最低内容与英文写作风格。
- [C4 模型](https://c4model.com/)：系统上下文图与容器图；[Diátaxis](https://diataxis.fr/)：教程、操作指南、参考、原理四类文档分开写。
- [REUSE 规范 3.3](https://reuse.software/spec-3.3/)：版权声明要写权利人，建议写年份。
- [中文文案排版指北](https://github.com/sparanoid/chinese-copywriting-guidelines)：中英文混排的空格与标点。

可借鉴的 README：

- [astral-sh/uv](https://github.com/astral-sh/uv)：一句话定位之后直接给深浅色两版的对比图；Highlights 用短列表。
- [oven-sh/bun](https://github.com/oven-sh/bun)：居中页头：Logo、标题、一行导航，入口少而准。
- [supabase/supabase](https://github.com/supabase/supabase)：用一张架构图讲清各组件的关系。它的深浅色 Logo 用的是旧的 `#gh-dark-mode-only` 写法，本规范改用 `<picture>`。
- [RichardLitt/standard-readme](https://github.com/RichardLitt/standard-readme)：章节顺序的成文规范，本身提供中英文 README。

本规范把上述资料整理成约定。章节名、行数、图片尺寸、徽章与双语写法是本规范的选择，不是 GitHub 的强制要求。
