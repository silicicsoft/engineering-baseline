<!-- 由工程基线套件生成，参数在仓根 engineering-kit.toml，不在本仓手改。 -->
# 基线落地规范

本规范是[工程基线](baseline/README.md)在 {{product}} 的落地约定，写明基线留给工程决定的事项：文档目录与文件名、代码风格的统一入口与门禁、AGENTS 的内容归属与检查入口、README 的译文与版权节。规范怎么写、代码风格、AGENTS、命名、README 与终端输出的要求以 `baseline/` 下的各规范为准。

本规范的用词按[规范编写规范](baseline/authoring.md#5-用词)理解。

## 1 文档

| 类型 | 目录 |
| --- | --- |
{{doc_type_rows}}

- 本仓的规范与其他文档，文件名用{{naming_rule}}；决策记录写作 `{{decision_name}}`。{{#if doc_management_link}}目录放置的细则见[文档管理]({{doc_management_link}})。{{/if}}
- `baseline/` 是公开仓 engineering-baseline 的 git 子模块，钉在一个提交上{{#if snake_naming}}，文件名保持该仓的 kebab-case{{/if}}；规范不在本仓修改，需要调整时改 engineering-baseline，再在本仓升级子模块并运行 `kit.py apply`。
- 偏离说明写在相关的{{deviation_place}}中，内容按[规范编写规范](baseline/authoring.md#73-冲突与偏离)。
- 规范的文件名、标题、章节编号、用词说明、替代用词、“验证”章与索引由套件的 `kit.py check` 核对；篇幅、链接与锚点按[规范编写规范](baseline/authoring.md#10-验证)人工核对。

## 2 代码风格

- 统一入口是 `tool/code_style.sh`，提供 `check`、`fix` 与 `format`。
- 格式化与 lint 的配置在仓根：{{config_files}}。{{#if has_dart}}除 `analysis_options.yaml` 外，{{/if}}这些配置由套件生成，不在本仓手改。
- 工具版本：{{#if has_dart}}Dart 与 Flutter 随 `{{flutter_sdk}}` 指向的 SDK；{{/if}}{{#if has_swift}}swift-format 随 Xcode；{{/if}}其余工具缺失时，统一入口给出安装提示。
- 统一入口除[代码风格规范](baseline/code-style.md#12-范围与例外)所列目录外，另外跳过 {{skip_dirs}}{{#if has_submodules}} 与子模块 {{submodules}}{{/if}}。
{{#if has_python}}- `ruff.toml` 把 `target-version` 设为 `{{python_target}}`，原因是脚本用 `python3` 运行，可能落到 macOS 自带的 Python {{python_version}}。
{{/if}}{{#if has_kotlin}}- Android Lint 不进门禁，原因是它要完整的 Gradle 构建；原生改动以 Android 构建与设备验证为证据。
{{/if}}- 整仓格式化可用套件的 `kit.py format-commit` 生成单独的提交，并登记进 `.git-blame-ignore-revs`。

门禁：

| 位置 | 范围 | 档位 |
| --- | --- | --- |
{{#if has_project_git}}| `project_git.sh push` 提交前 | 本次暂存的文件 | 格式与 lint{{#if has_dart}}；Dart 用 `dart analyze --fatal-infos` 分析这些文件{{/if}} |
{{/if}}| 手动运行 `tool/code_style.sh check` | 全部第一方源码 | 格式与 lint{{#if has_dart}}；Dart 用 `dart analyze --fatal-infos` 分析整个工程{{/if}} |
{{#if has_project_git}}
门禁失败时 `project_git.sh push` 停止，不提交、不 push。
{{/if}}

## 3 AGENTS

[AGENTS 维护规范](baseline/agents-maintenance.md#21-内容归属)的内容归属表在本仓追加下列条目：

| 内容 | 维护位置 |
| --- | --- |
| 代码格式与 lint 的入口与门禁 | 本规范第 2 章 |
{{ownership_rows}}

- 根 `AGENTS.md` 里由套件托管的“工程规范”一节不在本仓手改。
- 指令文件的静态检查入口是套件的 `kit.py check`。

## 4 README

{{#if has_copyright}}- 默认页是中文 `README.md`{{#if has_translations}}，译文是 {{translation_files}}，切换与双语维护按[README 写作规范](baseline/readme-writing.md#5-中英文切换){{/if}}{{#unless has_translations}}，不提供译文{{/unless}}。
- “版权”节是 README 的最后一节，权利人是 {{readme_holder}}；{{#if readme_license}}本仓以 {{readme_license}} 许可发布，仓根附带 `LICENSE`{{/if}}{{#unless readme_license}}本仓为专有资料，仓根不放 `LICENSE`{{/unless}}。
- {{#if readme_feedback}}“支持与反馈”节的入口是 {{readme_feedback}}。{{/if}}{{#unless readme_feedback}}README 不设“支持与反馈”节。{{/unless}}

版权节逐字采用下面的写法{{#if other_translations}}；{{other_translations}} 的版权节由默认页的写法翻译，权利人与年份不变{{/if}}：

```markdown
{{copyright_block}}
```
{{/if}}{{#unless has_copyright}}- 版权节的权利人尚未确定：在参数清单的 `[readme]` 填写 `copyright_holder` 与 `copyright_year` 后运行 `kit.py apply`；填写前 `kit.py check` 不通过。
{{/unless}}
## 5 验证

- `python3 {{standards_dir}}/baseline/kit/kit.py check --target .`：核对 `baseline/` 以子模块接入，本文件、仓根配置、`tool/code_style.sh` 与各托管段落与钉住的基线一致；核对规范目录下本仓的规范（索引与本文件除外）的文件名、标题、章节编号、用词说明、替代用词、“验证”章与索引，README 的版权节与第 4 章一致，`AGENTS.md` 的体积与 Skill 软链，并给落地项打分；加 `--run` 另跑 `tool/code_style.sh check`。它只证明静态一致，不证明构建、测试或业务行为。
- 其余要求按 `baseline/` 下各规范的“验证”章。
