# 代码风格规范

本规范规定第一方源码的格式化、lint 与写法依据，适用于 Go、Rust、Swift、Kotlin、Java、TypeScript、JavaScript、Python、Shell、C、C++、Objective-C、PowerShell、SQL 与 Dart 源码；工程用到哪种语言，就适用该语言的条目。不包含：标识符命名，见[命名规范](naming.md#31-各语言写法)；架构、接口与数据库语义，见工程的专项规范；第三方、上游分支与生成的代码，按原项目风格处理（见 1.2）。统一入口、唯一配置与门禁的位置由工程的[落地约定](README.md#落地约定)写明。

本规范的用词按[规范编写规范](authoring.md#5-用词)理解。

## 1 通用要求

### 1.1 工具与配置

- 每种语言应使用第 2 章所列的格式化器与 lint；格式化器的输出就是唯一正确的格式，不应手工调整。
- 工程应提供一个统一入口：`check` 检查格式与 lint，`fix` 格式化并做可自动修复的 lint，`format` 只格式化；后接路径时只处理这些文件。缺少所需工具时应以失败退出，并给出安装提示。
- 格式化与 lint 的配置应只在一处维护。由统一入口同步到各处的副本不应手改，与唯一来源不一致即为失败。
- 工具默认值能满足时，不应另写配置。
- lint 应取各工具的默认或推荐规则集。告警与错误都算失败；info、style 一类提示不算，Dart 例外（见 2.12）。
- 某条规则与工程约定冲突、需要整体关闭时，应在唯一配置中关闭并写明理由，同批写进工程的落地约定。
- 工具版本应只在一处登记；升级带来的新告警应在同一批次消除，格式变化按 1.4 单独提交。

### 1.2 范围与例外

- 统一入口检查已跟踪与未被忽略的新文件，跳过 `third_party`、`third-party`、`vendor`、`node_modules`、`dependencies`、`external`、`generated` 目录；子模块由它自己的仓库检查。工程另有生成目录的，在落地约定中列出。
- 其他第三方代码、上游分支、生成代码与须按字节原样保留的文件，应在仓根 `.gitattributes` 用 `linguist-vendored` 或 `linguist-generated` 标出并写明原因，以便门禁与 GitHub 统计一致跳过。
- 带标准头 `// Code generated ... DO NOT EDIT.` 的 Go 文件，以及 Dart 的生成后缀 `.g.dart`、`.freezed.dart`、`.gr.dart`、`.mocks.dart`，按生成代码跳过。
- 单处例外应使用工具自带的行内抑制并写明理由，例如 `# noqa: BLE001 - 命令行入口统一报错`、`// biome-ignore lint/<组>/<规则>: 理由`、`# shellcheck disable=SC2034 # 理由`、`// swift-format-ignore: 规则`（理由写在上一行）、Dart 的 `// ignore: <规则>`（理由写在上一行）、Kotlin 的 `@SuppressLint`、PowerShell 的 `SuppressMessageAttribute`。
- 不应整文件或整目录关闭规则；Dart 的 `// ignore_for_file:` 只用于生成文件。

### 1.3 跨语言基础

- 仓根应有 `.editorconfig`：UTF-8、LF、文件以换行结尾、去掉行尾空白，缩进按第 2 章。Zed、Xcode、Android Studio、VS Code 与 shfmt 都读取它。
- YAML、TOML、JSON、XML、Gradle 与 Markdown 只受 EditorConfig 约束，不进格式化门禁。

### 1.4 提交

- 提交前应对改动的文件运行统一入口的 `fix`。
- 整仓或整目录的格式化，包括工具升级带来的格式变化，应单独提交，不与业务改动混在一起。
- 单独的格式化提交应登记进仓根 `.git-blame-ignore-revs`，以便 `git blame` 与 GitHub 跳过它；本地执行 `git config blame.ignoreRevsFile .git-blame-ignore-revs` 后生效。

## 2 各语言

### 2.1 总表

| 语言 | 风格依据 | 格式化 | lint | 缩进 |
| --- | --- | --- | --- | --- |
| Go | Effective Go、Go Code Review Comments | gofmt | `go vet` | Tab |
| Rust | Rust Style Guide、Rust API Guidelines | rustfmt | clippy 默认组 | 4 |
| Swift | Swift API Design Guidelines | swift-format（随 Xcode） | swift-format lint | 4 |
| Kotlin | Kotlin coding conventions、Android Kotlin style guide | ktfmt kotlinlang 风格 | Android Lint | 4 |
| Java | AOSP Java code style | google-java-format `--aosp` | Android Lint | 4 |
| TypeScript、JavaScript | Google TypeScript Style Guide | Biome | Biome 推荐集；类型检查 `tsc` | 2 |
| Python | PEP 8 | Ruff | Ruff 默认规则集 | 4 |
| Shell | Google Shell Style Guide | shfmt | ShellCheck | 2 |
| C、C++、Objective-C | ESP-IDF Style Guide、Google C++ Style Guide | clang-format（随 Xcode） | 编译器告警 | 4 |
| PowerShell | PoshCode Practice and Style | `Invoke-Formatter` | PSScriptAnalyzer | 4 |
| C# | .NET 编码约定、框架设计准则 | `dotnet format whitespace` | 构建期 .NET 分析器 | 4 |
| SQL | — | — | — | 2 |
| Dart | Effective Dart | `dart format` | `dart analyze --fatal-infos` | 2 |

### 2.2 Go

- 格式只由 gofmt 决定，不另用 gofumpt 一类的工具。
- `go vet` 按 Go 模块执行，需要编译。

### 2.3 Rust

- rustfmt 用默认配置，`style_edition` 随包的 `edition`；仓内不应提交 `rustfmt.toml`。
- clippy 按 Cargo 工作区执行 `--all-targets`，告警即失败，需要编译。

### 2.4 Swift

- swift-format 把缩进改为 4 空格，与 Xcode 编辑器默认一致；关闭 `OnlyOneTrailingClosureArgument`，原因是 SwiftUI 视图以 `@ViewBuilder` 内容作尾随闭包、动作作闭包参数是官方 API 的常用写法。其余规则取默认。
- swift-format 的配置一写规则表就要列全，未列出的规则视为关闭；升级 Xcode 后应用 `swift-format dump-configuration` 对比并补齐新规则。
- `swift-format lint --strict` 同时检查格式与 lint 规则。

### 2.5 Kotlin 与 Java

- Kotlin 用 ktfmt 的 kotlinlang 风格，Java 用 google-java-format 的 AOSP 风格；两者无配置文件。
- Android Lint 按 Gradle 工程执行，需要编译；告警应升为失败。依赖、AGP 与 SDK 的新版本提示宜关闭，原因是版本应在登记处统一升级，且这类提示随联网结果变化。
- 暂时无法修复的存量问题可登记在模块目录的 `lint-baseline.xml`，同时按[规范编写规范](authoring.md#73-冲突与偏离)写偏离说明；新问题照常失败。
- 不经 Gradle 构建的 Java（如 AOSP 模块）只做格式检查。

### 2.6 TypeScript 与 JavaScript

- Biome 只改缩进为空格、字符串为单引号，其余取默认（行宽 80、语句以分号结尾）。
- Biome 推荐集中关闭或调整三条：`noNonNullAssertion`，`!` 是 strict 模式下的显式断言；`noImgElement`，静态导出的站点不经 Next.js 图片优化；`useExhaustiveDependencies` 不报“多余依赖”，与 React 官方规则一致，effect 可以用额外依赖作触发条件。
- 类型检查由各工程的构建执行 `tsc`，`tsconfig.json` 应开启 `strict`。
- 自有键判断用 `Object.hasOwn`。运行环境低于 ES2022 的（如插件沙箱、按 ES2020 输出的库）保留 `Object.prototype.hasOwnProperty.call`，在该行用 `// biome-ignore lint/suspicious/noPrototypeBuiltins: 理由` 写明运行环境。
- Biome 把 `.js` 当 ES 模块，会把 `'use strict'` 当作多余删掉；经 `<script>` 加载的经典脚本与 CommonJS 脚本保留它，在上一行用 `// biome-ignore lint/suspicious/noRedundantUseStrict: 理由` 说明。超过 Biome 1 MiB 上限的生成文件在 `.gitattributes` 标为 `linguist-generated`。
- 不应用 ESLint 或 Prettier 做格式与通用 lint。ESLint 只用于 Biome 没有等价规则的检查，例如平台官方插件规则与 `@typescript-eslint/naming-convention` 命名检查（见[命名规范](naming.md)）。

### 2.7 Python

- Ruff 的格式与规则集都取所固定版本的默认值；升级 Ruff 时默认规则集可能变化，按 1.1 消除新告警。
- 脚本的最低运行版本与 Ruff 的缺省目标不同时，只设置 `target-version`。
- 不做类型检查。

### 2.8 Shell

- shfmt 从 `.editorconfig` 读取 2 空格缩进与 `case` 分支缩进。
- ShellCheck 跟随 `source`，路径相对脚本所在目录（`.shellcheckrc` 的 `source-path=SCRIPTDIR`）；告警及以上算失败。
- 无扩展名的脚本按首行解释器识别，只检查 `sh` 与 `bash`。

### 2.9 C、C++ 与 Objective-C

- C 与 C++ 共用一份 clang-format 配置：以 Google 为基础，缩进 4、行宽 120、函数大括号换行、指针靠名，与 ESP-IDF 风格一致；Objective-C 另有一节。
- 格式化不应重排 `#include`，原因是头文件顺序可能影响宏与类型的可见性。
- 宏续行里的长尾注释，clang-format 要两遍才稳定；统一入口的 `fix` 应重复格式化到检查通过（最多三遍）。
- lint 由编译器承担：工程应开启 `-Wall` 一类的告警，构建输出宜没有告警。

### 2.10 PowerShell

- `Invoke-Formatter` 用 PSScriptAnalyzer 自带的 OTBS 格式设置；`Invoke-ScriptAnalyzer` 用默认规则集。独立运行的脚本可关闭 `PSUseShouldProcessForStateChangingFunctions` 与 `PSAvoidUsingWriteHost`：内部函数不对外提供 `-WhatIf`，界面提示按[终端输出规范](terminal-output.md)写到控制台。
- 含非 ASCII 字符的脚本应以带 BOM 的 UTF-8 保存，原因是 Windows PowerShell 5.1 按系统代码页读取不带 BOM 的脚本；统一入口的 `fix` 应补上 BOM。

### 2.11 SQL

- SQL 不设格式化与 lint，只受 EditorConfig 约束；迁移的安全性由迁移测试证明。

### 2.12 Dart

- `dart format` 用默认行宽 80 与所固定 SDK 的格式风格，不另写 `formatter` 配置。
- lint 规则集取 `analysis_options.yaml` 的配置，例如 flutter_lints。推荐规则集只以 info 级别报告，因此 Dart 的 info 也算失败，任何诊断都应清零。整个工程与指定文件都用 `dart analyze --fatal-infos`；Flutter 工程也不用 `flutter analyze`，原因是它不报分析器插件（如 riverpod_lint）的诊断，整仓检查与提交前按文件检查的结果会不一致（2026-12-02）。
- 在 `analysis_options.yaml` 新增排除目录或降低诊断级别时，应在该处注释理由。
- 生成文件不应手改，应改声明后重新生成。
- 统一入口的 `fix` 不应借 `dart fix` 改动 `pubspec.yaml`；依赖变更按正常需求单独处理。

### 2.13 C#

- 格式化用 .NET SDK 自带的 `dotnet format whitespace`：缩进与换行取 `.editorconfig`，其余取 SDK 默认（大括号独占一行）；不另用 CSharpier 一类的工具。`--folder` 模式不还原、不编译，可以只检查指定文件。
- lint 由构建期的 .NET 分析器承担：`Directory.Build.props` 设 `AnalysisLevel` 为 `latest-recommended`，开启 `EnforceCodeStyleInBuild` 与 `TreatWarningsAsErrors`，构建应零告警。分析器需要编译，不进按文件的提交前检查。
- 确需压制单条诊断时用 `[SuppressMessage]` 并写 `Justification`，不在配置里整条关闭。

## 3 门禁

统一入口应接入下列位置，失败时退出非零，并停止后续的提交、推送或构建：

| 位置 | 范围 | 档位 |
| --- | --- | --- |
| 提交前或推送前 | 本次提交或推送的文件 | 格式与不需编译的 lint |
| 持续集成或构建流水线 | 工程或构建任务的目录 | 格式与 lint；需要编译的 lint 在依赖准备好之后运行 |

- 需要编译的 lint（`go vet`、clippy、Android Lint）不进提交前门禁时，工程应在落地约定中写明它在哪里运行。
- 门禁的具体位置与命令由落地约定写明。

## 4 验证

- 配置漂移：统一入口同步配置时，应提供核对副本与唯一来源一致的检查。
- 格式与 lint：第 3 章的门禁。统一入口自身应有回归测试。
- C、C++ 与 Objective-C 的编译器告警、TypeScript 的 `tsc`、Kotlin 与 Swift 的编译告警：以工程构建输出为证据。
- 行内抑制是否写明理由：评审时人工核对。

## 5 依据

以下资料于 2026-12-01 核对：

- [Effective Go](https://go.dev/doc/effective_go)、[Go Code Review Comments](https://go.dev/wiki/CodeReviewComments)
- [Rust Style Guide](https://doc.rust-lang.org/style-guide/)、[Rust API Guidelines](https://rust-lang.github.io/api-guidelines/)
- [Swift API Design Guidelines](https://www.swift.org/documentation/api-design-guidelines/)、[swift-format](https://github.com/swiftlang/swift-format)
- [Kotlin coding conventions](https://kotlinlang.org/docs/coding-conventions.html)、[Android Kotlin style guide](https://developer.android.com/kotlin/style-guide)、[ktfmt](https://github.com/facebook/ktfmt)、[AOSP Java code style](https://source.android.com/docs/setup/contribute/code-style)
- [Google TypeScript Style Guide](https://google.github.io/styleguide/tsguide.html)、[Biome](https://biomejs.dev/)
- [PEP 8](https://peps.python.org/pep-0008/)、[Ruff](https://docs.astral.sh/ruff/)
- [Google Shell Style Guide](https://google.github.io/styleguide/shellguide.html)、[ShellCheck](https://www.shellcheck.net/)、[shfmt](https://github.com/mvdan/sh)
- [ESP-IDF Style Guide](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/contribute/style-guide.html)、[Google C++ Style Guide](https://google.github.io/styleguide/cppguide.html)、[ClangFormat](https://clang.llvm.org/docs/ClangFormat.html)
- [PoshCode Practice and Style](https://github.com/PoshCode/PowerShellPracticeAndStyle)、[PSScriptAnalyzer](https://learn.microsoft.com/en-us/powershell/utility-modules/psscriptanalyzer/overview)
- [.NET 编码约定](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/coding-conventions)、[框架设计准则](https://learn.microsoft.com/en-us/dotnet/standard/design-guidelines/)、[dotnet format](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-format)、[.NET 代码分析](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/overview)（2026-12-08 核对）
- [Effective Dart](https://dart.dev/effective-dart)、[dart format](https://dart.dev/tools/dart-format)、[flutter_lints](https://pub.dev/packages/flutter_lints)、[Dart 分析器配置](https://dart.dev/tools/analysis)
- [EditorConfig](https://editorconfig.org/)、[Linguist 覆盖属性](https://github.com/github-linguist/linguist/blob/main/docs/overrides.md)、[git blame --ignore-revs-file](https://git-scm.com/docs/git-blame#Documentation/git-blame.txt---ignore-revs-fileltfilegt)
