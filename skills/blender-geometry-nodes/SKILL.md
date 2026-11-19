---
name: blender-geometry-nodes
description: 设计、创建、修改与检查 Blender 几何节点系统，组织字段、属性域、实例、曲线与 Repeat 的实际观察和验收；用于几何节点插件与公共 CLI 协作，不替代普通建模或资产编目技能。
metadata:
  version: 0.1.1
---

# Blender 几何节点

## 当前状态与入口

本技能是几何节点专项方法入口。Geometry Nodes Workflow 0.1.1 搭配 CLI 快照 0.55.0，已实测 Windows Blender 5.3.0（02f0899d78e3）与 5.2.1 LTS（9e2066aef7ef）。版本改变后重新核对相应 RNA。两入口、可靠性和独立技能演练已有本机证据，三案例技术展示及参数对比曾获用户认可；限定范围见[公开验收说明](https://github.com/tsist/blender-geometry-nodes-workflow/blob/main/docs/VALIDATION.md)。公开副本保持技能0.1.1及原工作规则，只适配路径与证据引用。

先将 `BLENDERCTL_ROOT` 指向匹配的blender-geometry-nodes-workflow源码checkout绝对路径，`BLENDER_PATH` 指向实际Blender；独立安装的技能不自动带有CLI或Blender。真实入口为 `geometry describe/run/inspect/session`；JSON命令用 `geometry.run/inspect/session`。从checkout运行 `./blenderctl.ps1 geometry describe`，按需读 `--operation run|inspect|manifest|report --schema` 或 `--section context|targets|preview|observations`。正式运行显式提供全局 `--blender`、独立 `--jobs-dir`，复杂请求使用UTF-8 JSON；全局参数在子命令前。

当前合同读checkout的 `docs/cli/几何节点工作流.md` 和live describe；[公开合同](https://github.com/tsist/blender-geometry-nodes-workflow/blob/main/docs/cli/几何节点工作流.md)便于浏览。后台结合同级blender-cli技能，不照旧node合同猜参数或沿用旧Repeat预算。

区分三种结论：原生节点/RNA被发现；结构或参数读写通过；具体效果经实际求值、参数变化与重开验证。它们不能互相代替。

## 方法与保护边界

先把目标拆成输入几何、生成关系、字段消费上下文、公开参数及可观察输出。技术信息从实际场景读取；用户已确认的范围和规格直接采用。

插件管理核心组；稳定外层 wrapper 提供公开参数和外部用户节点区。重建仅替换受管核心，保留兼容参数及用户区。核心内部手改先给出实际差异和替换范围；不兼容参数变化停止受影响目标，保留旧状态并提出迁移办法。

默认隔离目标及受管嵌套引用，共享必须显式。已有图先读取与检查，再按授权复制或接管明确组，保留原件。布局、显示名和 users 计数不能独自证明身份、所有权或消费者范围。

需要设计图、更新参数、接管已有图或选择执行入口时，读 [workflow.md](references/workflow.md)。需要交付、定位求值问题或判定工具可靠性时，读 [acceptance.md](references/acceptance.md)。

## 知识与交付

实际合同、运行结果和当前版本优先。知识不足时查匹配版本的官方资料、实际RNA并做最小运行实验；宿主有项目Wiki时回读原文及适用范围，没有该能力不臆称检索或写入。新结论按当前项目已有知识/审计流程留证，不在技能目录另建长期知识库。发现360个原生可创建节点仅证明注册和默认创建，不证明所有效果。

原私人Wiki、需求访谈和WM不随本包公开，也不继承对新任务的授权。公开验证与可移植示例在checkout `docs/VALIDATION.md`、`docs/RELEASE_VERIFICATION.md`、`examples/`。原案例认可不保证新任务效果；后续节点、版本、平台和范围按当前用户目标分别实测。
