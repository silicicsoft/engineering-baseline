<!-- engineering-kit:begin（由工程基线套件生成，参数在 engineering-kit.toml，不在本仓手改） -->
## 工程规范

- 代码格式与 lint：改动的文件提交前运行 `tool/code_style.sh fix <文件>`，整仓格式化单独提交；规则见[代码风格规范]({{baseline_link}}/code-style.md)与[基线落地规范]({{adoption_link}}){{#if has_project_git}}，`project_git.sh push` 提交前会检查暂存的文件{{/if}}。
- 新建或修改规范时读[规范编写规范]({{baseline_link}}/authoring.md)；命名、README 与终端输出的通用规范在同目录。
- 本文件是 Codex 与 Claude Code 共用的唯一指令源，不新增 CLAUDE.md；修改时按[AGENTS 维护规范]({{baseline_link}}/agents-maintenance.md)检查体积、链接和规则归属。
<!-- engineering-kit:end -->
