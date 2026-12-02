# 命名规范

本规范规定第一方对象名称的通用规则，以及路径、源码符号、数据与协议、配置、资源、App 资源与设备协议的写法和改名方式。名称由消费它的系统和所在命名空间决定：语言、协议和平台的固定入口与不可变身份按其自身合同，本规范只约束剩余可以自由命名的对象。不包含：规范文档自身的文件名，见[规范编写规范](authoring.md#3-命名)；仓库、分支与标签、发布单元、设备等工程自有命名空间的具体写法，由工程的[落地约定](README.md#落地约定)写明。

本规范的用词按[规范编写规范](authoring.md#5-用词)理解。

## 1 通用规则

### 1.1 先分对象，再定拼写

- 命名前应先区分展示名、机器身份、源码符号、协议值、存储对象和平台安装身份，再按所在命名空间确定拼写。品牌展示名不应用来反推仓库名或 Bundle ID。
- 同一命名空间内，一个概念只用一个术语。跨命名空间通过 Schema、manifest 或显式 DTO 映射，不应递归转换任意 JSON、路径和 ID。
- 名称不应包含密码、Token、私人邮箱等值，也不应以 `secure` 之类的词代替权限校验。

### 1.2 词法

- 实体和类型用单数，集合用复数，操作用动词，已发生的事件用过去式，布尔名称用肯定判断。
- `get`、`list`、`find`、`create`、`update`、`delete`、`remove`、`parse`、`validate` 应与实际行为一致。
- 不应使用无职责的 `Manager`、`Helper`、`Util`，也不应使用长期存在的 `new`、`old` 后缀。
- 没有类型保障的数值应在名称中写明单位，例如 `timeout_ms`、`size_bytes`、`amount_minor`（配 `currency`）。时刻用 `created_at`，日期用 `billing_date`，二者不混用；数字 epoch 写明单位，如 `expires_at_unix_ms`。

### 1.3 大小写格式

第一方普通语义 token 使用下列格式：

| 格式 | 正则 |
| --- | --- |
| kebab-case | `^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$` |
| snake_case | `^[a-z][a-z0-9]*(?:_[a-z0-9]+)*$` |
| UPPER_SNAKE_CASE | `^[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*$` |

这些正则不适用于版本、数字 ID、locale、反向域名、平台前后缀和外部不透明值。长度按实际消费者验证。

缩写按语言惯例投影：Go、Swift 写 `userID`、`HTTPClient`；TypeScript、Java、Kotlin、Dart 写 `userId`、`HttpClient`；Python 和普通 wire 字段写 `user_id`。各语言不强求同一拼写。

### 1.4 外部固定名保持原样

下列名称保持原样，不按本规范改写：

- 工具固定入口：`README.md`、`AGENTS.md`、`LICENSE`、`Dockerfile`、`Package.swift`、`Info.plist`、`Android.bp`、`go.mod`、`package.json`、`Cargo.toml`、`pubspec.yaml`、`boot.py` 等；
- 带发现语义的后缀与框架入口：`_test.go`、`.d.ts`、ESM 与 CommonJS 后缀、`page.tsx`、`+page.svelte`、文件路由的特殊段；
- 协议与标准的固定键：OpenAPI 与 JSON Schema 关键字、OAuth 与 JWT 字段、CloudEvents 标准属性、OpenTelemetry 标准键、MongoDB `_id`、MySQL `PRIMARY`、SRV 与 ACME 记录中的下划线；
- 平台与商店分配的身份：浏览器扩展、编辑器插件与商店分配的 ID，Linux kernel、STL、JNI、SDK ABI、Android 生命周期回调等精确接口；
- 生成文件、原样保存的第三方源码、审计事实和已执行的迁移历史。生成文件应从生成器、Schema 或模板修改。

自创入口不因已有读取器而豁免。构建生产者与源码消费者共同绑定的注入符号属于机器装配接口，按其合同保留。

## 2 路径

- 普通职责目录、文档与配置文件名、自有截图与静态资源应使用 kebab-case，扩展名小写。编译器消费的包目录按语言规则。工程已统一采用其他格式的，在落地约定中写明。
- README 译文命名为 `README.<locale>.md`，locale 使用 BCP 47 规范拼写，如 `README.en.md`、`README.zh-CN.md`；按语言分目录时为 `docs/<locale>/README.md`。该写法只用于 README。
- 路径应能跨平台使用：不含空格、控制字符、结尾空格或点、Windows 不接受的字符与保留设备名；同级不应只有大小写不同；普通路径不以 `-` 开头。
- 只改大小写的改名应经过一个不冲突的临时路径，并在大小写敏感的文件系统上构建验证，不应依靠 `core.ignoreCase` 或未跟踪的旧文件掩盖问题。
- 移动子模块时，同时核对 gitlink、`.gitmodules`、gitfile 与引用该路径的脚本。

## 3 源码

### 3.1 各语言写法

| 语言 | 文件与包 | 符号 |
| --- | --- | --- |
| Go | 文件 snake_case；package 简短小写、不含 `_` 与 `-`；外部测试包 `<name>_test` | 导出 PascalCase，私有 lowerCamelCase，缩写如 `ServeHTTP`、`requestID` |
| Python、MicroPython | 文件与包 snake_case；启动入口原样 | 类型 PascalCase，函数与变量 snake_case，常量 UPPER_SNAKE_CASE；不自造双下划线名 |
| TypeScript、JavaScript | 普通源码文件和目录 kebab-case，组件文件也是 | 类型与组件 PascalCase，函数与变量 lowerCamelCase，Hook 为 `useXxx`；语义常量与 enum 成员 UPPER_SNAKE_CASE |
| Swift | 类型主文件、package、target、module PascalCase；扩展文件 `Type+Capability.swift` | 类型 PascalCase，成员与 enum case lowerCamelCase；参数标签和平台 selector 属于接口 |
| Kotlin、Java | package 全小写；主类型文件与类型同名 | 方法与变量 lowerCamelCase，常量与 enum 成员 UPPER_SNAKE_CASE；重写的签名原样 |
| Rust | 文件、module、函数 snake_case；Cargo package 与可执行程序 kebab-case，library crate snake_case | 类型、trait、enum variant PascalCase，常量 UPPER_SNAKE_CASE |
| C、ESP-IDF | 文件与组件 snake_case | 函数与变量 snake_case，跨组件 API 带组件前缀，typedef `<component>_<noun>_t`，宏与枚举值 UPPER_SNAKE_CASE |
| C++ | 文件、namespace、变量 snake_case | 类型与普通函数 PascalCase，常量与枚举值 `kPascalCase`，类数据成员以 `_` 结尾 |
| Shell | 内部脚本与库 snake_case，人工使用的 CLI kebab-case | 函数与局部变量 snake_case，环境变量与常量 UPPER_SNAKE_CASE；不覆盖系统变量 |
| PowerShell | `Verb-Noun`，用 Approved Verb 与单数名词 | 参数与变量 PascalCase |
| Dart | 文件、目录、library 与 pub package snake_case | 类型、扩展与 typedef PascalCase，成员、变量、常量与 enum 值 lowerCamelCase；私有以 `_` 开头 |
| Objective-C | 主类型文件与类型同名；category 文件 `Type+Capability` | 公开类与协议用受控前缀加 PascalCase，方法、selector 与属性 lowerCamelCase；系统与 SDK 的 selector 原样 |
| Ruby | 文件 snake_case | 类与模块 PascalCase，方法与变量 snake_case，常量 UPPER_SNAKE_CASE；`?`、`!` 后缀按真实语义 |

Compose 的 `@Composable` 返回 `Unit` 时用 PascalCase 名词，返回值时用 lowerCamelCase；在内部 `remember` 并返回可变对象的工厂命名为 `rememberXxx`。Web 普通静态路由段用 kebab-case，路由参数名用 snake_case。

引入上表之外的语言时，应先按该语言官方惯例在本表补一行，再开始使用。

### 3.2 包与发布身份

仓库身份不等于包名或 import 路径，二者分别声明：

- Go：module path 与 package 名分开；
- npm：受控 scope 下的 kebab-case 包名；
- Python：distribution 用 kebab-case，import 用 snake_case；
- SwiftPM：package、target、module 用 PascalCase，dependency identity、product 与二进制分别声明；
- JVM：package 小写，artifact 用 kebab-case；
- Dart：pub package 用 snake_case，与 import 路径一致。

## 4 数据与协议

### 4.1 存储

- SQL 的 database、schema、table、column、index、constraint 与 MongoDB 的 database、collection、字段应使用 snake_case；可数实体的表和 collection 用复数，如 `payment_orders`。ORM 类型用单数并显式映射。
- SQL 主键默认为 `id`，外键为 `<被引用实体单数>_id`。普通索引前缀 `ix_`，唯一约束 `uq_`，外键 `fk_`，CHECK `ck_`，视图 `vw_`，后接表名与用途。不应依靠引号保留混合大小写。
- Redis 只作可重建缓存，key 写作 `<owner>[:<env>]:<resource>:v<schema_version>:<id>[:<purpose>]`。静态段用 snake_case，动态 ID 编码为合法的单段；只有真正隔离多个环境时才加 `<env>`。锁、幂等与去重的 key 按实际并发范围单独验证。
- 对象存储的固定路径段用 kebab-case，外部与业务 ID 原样保留。
- 本地设置和运行时翻译字典的 key 用点分 snake_case。持久化 key 改名时应迁移既有数据，不应以清空设置或恢复默认值代替迁移。

### 4.2 接口与消息

| 边界 | 写法 |
| --- | --- |
| REST 请求与响应、query 与 path 参数、multipart、自有 WebSocket、插件消息与 MCP payload | 字段 snake_case，嵌套字段相同；业务枚举值 snake_case |
| OpenAPI | Schema 名 PascalCase，operationId 用唯一的 lowerCamelCase，tag 用 kebab-case；path 参数与路由一致 |
| 请求关联 | 请求头 `Request-Id`，字段 `request_id`；真实追踪的 `trace_id`、`span_id`、`traceparent` 保持原义 |
| GraphQL | 类型与 input PascalCase，字段与参数 lowerCamelCase，枚举值 UPPER_SNAKE_CASE |
| Protobuf、gRPC | `.proto` 字段 snake_case，类型与 RPC PascalCase；ProtoJSON 输出按标准用 lowerCamelCase |
| 自有消息类型 | 点分 snake_case，写作“领域.动作”或“领域.事件” |
| MCP 工具名 | `<domain>.<resource>.<verb>` 三段，段内 snake_case |
| Kafka topic 与 group、RabbitMQ exchange 与 queue | kebab-case；RabbitMQ routing key 用点分领域事件 |
| CloudEvents 自有类型 | 反向域名前缀 |

HTTP 请求头按协议大小写不敏感处理，不应自定义大小写拒绝规则。

### 4.3 URL 与 locale

- 自有 URL 的静态段和页面 slug 用 kebab-case，集合资源用复数；除根路径外，规范 URL 不以 `/` 结尾。不透明 ID、签名 URL、第三方回调与用户 key 原样保留。
- locale 使用 BCP 47 规范拼写，如 `zh-CN`、`zh-Hant`。页面路径、消息文件、hreflang 与构建输出应一致；`og:locale` 只在有明确的 `language_TERRITORY` 映射时输出。
- DNS 主机标签用小写，证书、DNS、反向代理与源站的主机名应一致。

## 5 配置与资源

### 5.1 配置

- 自有 JSON、YAML、TOML 配置的 key 用 snake_case，环境变量用 UPPER_SNAKE_CASE，人工使用的 CLI 子命令与长选项用 kebab-case。
- 环境值只从 `dev`、`test`、`staging`、`prod`、`preview` 中选实际需要的；供应商固定值（如 `NODE_ENV=production`）在边界处显式映射。环境、渠道、构建配置、设备与地域应分别用独立字段表达。

### 5.2 发布身份

- 平台、架构、环境、渠道、制品类型应分别声明，显式映射到工具原生值；不靠拆分文件名推导。
- Apple Bundle ID、Android application ID 用受控反向域名，单独登记；不从仓库 slug 推导。

### 5.3 基础设施资源

- Compose 的自有 project、service、network、volume 用 kebab-case。改 key 不应导致已有卷或网络被重建为空。
- systemd 服务命名为 `<service-id>.service`；launchd Label 用受控反向域名，写作 `<反向域名>.<product>.<role>`。
- 一台设备只用一个稳定的别名称呼，不用硬件型号、旧名或系统自动生成的计算机名；设备的地址与连接信息只在一处登记。
- 采用 Kubernetes、Helm、Terraform、Ansible、CI 工作流或 Prometheus 时：资源名、chart、release 与 workflow 文件用 kebab-case；Terraform 逻辑符号、Ansible 变量与 group、CI 的 job／step／output ID、Prometheus 指标与 label 用 snake_case；Helm values 的自有 key 用 lowerCamelCase。云资源名按各供应商的字符、长度与唯一性约束单独核对。

## 6 App 资源与设备协议

- CSS class、自有 `data-*` 属性和 CSS 变量用 kebab-case。
- Android 普通资源用 snake_case，style 与 theme 用点分 PascalCase，attr 用 lowerCamelCase，styleable 用 PascalCase。Apple asset catalog、`.lproj`、`.xcstrings` 与 Android qualifier 原样保留。
- MQTT topic 用 `/` 分层，静态段用 kebab-case；设备 ID 编码为合法的单段，不应包含 `/`、`+`、`#`。topic 改名时应同时更新固件、发布与订阅方、Broker ACL、retained 消息与会话。
- ESP-IDF 的 NVS namespace 与 key 用 snake_case ASCII，各不超过 15 个字符；partition label 不超过 15 字节。Kconfig 声明不重复写生成的 `CONFIG_` 前缀。

## 7 改名

- 一次改名应覆盖全部消费者：声明、生成器、源码、测试、配置、持久化数据与运行面，一次收敛到最终名称。不保留旧名 alias、软链接、双字段读写、双 topic、旧路由或长期转换器。显式 DTO 映射是命名空间之间的正常边界，不属于兼容层。
- 一次性离线转换可以读取旧格式，完成后应删除迁移代码。不可改写的审计、签名回执和迁移历史保留原样，不作为新的执行入口。
- 切换前应查清已安装的客户端、离线设备、未刷新的页面与 Service Worker、队列、定时任务、外部回调和持久化对象。必要时先停写、排空，执行有边界的一次性转换，再装载最终制品并回读。
- 离线消费者无法同步切换、平台 ID 不可变或旧任务未处理完时，该改名批次不算完成；不应以默认设备、清空数据、新建空卷或旧名兼容路径宣称完成。
- 改名应保持业务数据、权限、目标绑定、有效凭据与安装身份不变。

## 8 验证

- 能用正则或清单判定的名称（文件名、分支、仓库名等），由工程约定的检查入口核对。
- 改名批次按受影响的边界逐项验证，并分别记录源码、本地测试与生产三个层面的证据：大小写敏感构建；序列化正反例与真实解码；Schema、数据查询与挂载；权限与幂等；制品、配置与部署目标的精确匹配；正式发布后的运行回读。旧字段在真实入口应被拒绝且没有业务副作用；HTTP 请求头的合法大小写和 ProtoJSON 的标准解析不作为负例。
- 其余名称在评审时人工核对。

## 9 依据

以下资料于 2026-12-02 核对：

- [Effective Go](https://go.dev/doc/effective_go#names)、[PEP 8](https://peps.python.org/pep-0008/#naming-conventions)、[Google TypeScript Style Guide](https://google.github.io/styleguide/tsguide.html#identifiers)、[Swift API Design Guidelines](https://www.swift.org/documentation/api-design-guidelines/)、[Kotlin coding conventions](https://kotlinlang.org/docs/coding-conventions.html#naming-rules)、[Rust API Guidelines](https://rust-lang.github.io/api-guidelines/naming.html)、[Google C++ Style Guide](https://google.github.io/styleguide/cppguide.html#Naming)、[Effective Dart：Style](https://dart.dev/effective-dart/style)
- [BCP 47](https://www.rfc-editor.org/info/bcp47)：locale 的规范拼写。
- [Protocol Buffers Style Guide](https://protobuf.dev/programming-guides/style/)、[Google AIP-122 资源名](https://google.aip.dev/122)：字段与资源命名。
