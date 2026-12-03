# 工程基线

与业务无关的通用工程规范，以及把它们落到工程里的套件。任何工程都可以用 git 子模块引入，规则只在本仓维护。

规范包括怎样写规范、代码风格、AGENTS、命名、README、终端输出和应用图标。规范正文不引用任何采用工程的路径、仓库名、检查器或事项编号，链接只指向本仓根目录的文档或外部网址；采用工程把本仓挂在自己的规范目录下，链接与锚点照样有效。各工程不同的部分（文档目录、统一入口、门禁位置等）由采用工程写在自己的落地约定里，见下文“落地约定”。

## 规范

| 文档 | 内容与适用范围 |
| --- | --- |
| [规范编写规范](authoring.md) | 文档类型、规范的内容边界、命名、骨架、用词（应／宜／可）、写法、生命周期与决策记录；编写或修改任何规范前读 |
| [代码风格规范](code-style.md) | 各语言的风格依据、格式化器与 lint、统一入口、提交与门禁 |
| [AGENTS 维护规范](agents-maintenance.md) | `AGENTS.md` 作为唯一指令源、内容归属与写法、Skill 目录、体积上限 |
| [命名规范](naming.md) | 名称的通用规则，以及路径、源码、数据与协议、配置、资源和改名的写法 |
| [README 写作规范](readme-writing.md) | README 的版式、章节、架构图与中英切换 |
| [终端输出规范](terminal-output.md) | 人工执行的脚本与 CLI 的输出形态 |
| [应用图标规范](app-icon.md) | Android（含自适应图标与主题图标）、iOS 与 Flutter 工程的启动图标，以及商店图标的素材、声明与验证；新增或更换应用图标前读 |

`configs/` 是各语言格式化与 lint 的唯一配置，`kit/` 是落地套件。

## 在其他工程中使用

前提：目标工程是 Git 仓库；本机有 Python 3.11 或更高版本。以下命令都在目标工程根执行，`docs/standards` 换成该工程的规范目录。

1. 以子模块引入本仓，位置固定为规范目录下的 `baseline/`：

   ```bash
   git submodule add https://github.com/silicicsoft/engineering-baseline.git docs/standards/baseline
   ```

2. 初始化：探测语言，写出参数清单 `engineering-kit.toml`，生成基线落地规范、仓根的格式化与 lint 配置、统一入口 `tool/code_style.sh` 与提交前门禁：

   ```bash
   python3 docs/standards/baseline/kit/kit.py init --target . --product "<产品名>"
   ```

3. 按工程实际补参数（文档目录、文件名风格、额外跳过的生成目录、AGENTS 内容归属、README 的版权权利人与译文），再生成一次：

   ```bash
   python3 docs/standards/baseline/kit/kit.py apply --target .
   ```

4. 整仓格式化单独提交，并登记进 `.git-blame-ignore-revs`；随后打分，修掉剩余的 lint：

   ```bash
   python3 docs/standards/baseline/kit/kit.py format-commit --target .
   python3 docs/standards/baseline/kit/kit.py check --target . --run
   ```

5. 删掉工程原有文档里与基线重复的内容，改为链接 `baseline/` 下的规范；本仓其余规范按规范编写规范改写，README 补上版权节，`check` 满分后提交。

同事和构建机克隆时带上子模块：`git clone --recurse-submodules`，已有的检出运行 `git submodule update --init`。参数、生成内容与打分项见 [kit/README.md](kit/README.md)。

## 升级

本仓更新后，在采用工程里升级子模块并重新生成，核对差异后提交：

```bash
git submodule update --remote docs/standards/baseline
python3 docs/standards/baseline/kit/kit.py apply --target .
python3 docs/standards/baseline/kit/kit.py check --target . --run
```

生成的文件在采用工程里被改过时，`apply` 报冲突、不覆盖。

## 落地约定

基线只写各工程都成立的要求。下列事项因工程而异，由采用基线的工程在自己的规范中写明；基线正文用“工程约定的……”指代它们。用套件接入的工程，规范编写、代码风格、AGENTS 与 README 的约定由套件生成为“基线落地规范”；命名与终端输出有工程自有的写法或共享实现时，写在工程自己的规范里。

| 基线 | 工程需写明 |
| --- | --- |
| 规范编写 | 规范与各类文档的目录、规范文件名的大小写格式、格式检查与链接检查入口、偏离说明的位置 |
| 代码风格 | 统一入口、唯一配置的位置、工具版本的登记处、门禁的位置与档位、额外跳过的生成目录、整体关闭的规则及理由 |
| AGENTS 维护 | 内容归属表中各类内容的位置、指令文件的检查入口 |
| 命名 | 仓库、分支与标签、发布单元、设备等工程自有命名空间的写法 |
| README 写作 | 版权节的写法、是否提供译文、反馈入口 |
| 终端输出 | 有共享实现时，它的位置 |
| 应用图标 | 图标源文件与单色层源图的位置、构建门禁中核对启动图标的入口 |

落地约定可以比基线更严，但不应与基线矛盾；发现矛盾时按[规范编写规范](authoring.md#73-冲突与偏离)处理。

## 维护

- 规则只在本仓修改，采用工程不改子模块里的文件。
- 某条要求只对一个工程成立时，写进该工程的落地约定，不写进基线。
- 改规范、配置或套件后运行 `python3 kit/test_kit.py`，它也核对规范之间的链接与锚点。
- 基线的规则变化时，提交说明写明影响，方便采用工程升级时核对落地约定。

## 版权

版权所有 © 2026 SilicicSoft LLC。以 [MIT 许可](LICENSE)发布。
