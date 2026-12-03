<!-- engineering-kit:begin（由工程基线套件生成，参数在仓根 engineering-kit.toml，不在本仓手改） -->
## 工程基线

`baseline/` 是公开仓 [engineering-baseline](https://github.com/silicicsoft/engineering-baseline) 的 git 子模块，钉在一个提交上，规范只在该仓维护；本仓的落地约定见[基线落地规范]({{adoption_file}})。落地规范、仓根的格式化与 lint 配置、`tool/code_style.sh` 由基线套件生成，不在本仓手改。改参数后运行 `python3 {{standards_dir}}/baseline/kit/kit.py apply --target .`；升级基线先 `git submodule update --remote {{standards_dir}}/baseline`，再运行同一条命令；`kit.py check --target . --run` 核对漂移并给落地项打分。

| 文档 | 内容与适用范围 |
| --- | --- |
| [基线落地规范]({{adoption_file}}) | 本仓的文档目录与文件名、代码风格的统一入口与门禁、AGENTS 的内容归属、README 的译文与版权节 |
{{baseline_rows}}
<!-- engineering-kit:end -->
