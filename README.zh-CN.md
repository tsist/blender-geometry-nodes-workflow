# Geometry Nodes Workflow 几何节点插件

通过插件与公共 CLI 创建、修改和检查可编辑几何节点图，并提供配套代理技能。

当前为 **插件 0.1.1、匹配 CLI 快照 0.55.0、几何节点技能 0.1.1**，GPL-3.0-or-later。已实测 Windows Blender 5.3.0（02f0899d78e3）与 5.2.1 LTS（9e2066aef7ef）。[验收范围](docs/VALIDATION.md)

## 下载与使用

[v0.1.1发布页](https://github.com/tsist/blender-geometry-nodes-workflow/releases/tag/v0.1.1)提供插件ZIP、源码ZIP、技能ZIP和SHA-256校验文件。

1. Blender「偏好设置 → 扩展 → 从磁盘安装」安装 `geometry-nodes-workflow-0.1.1.zip`。
2. 克隆或解压本仓库，准备独立安装的Python3.12+和Blender；设置实际 `--blender` 路径。
3. Geometry Workflow面板的CLI directory填写本仓 `tools/blenderctl` 绝对目录，New queue填写新的独立绝对目录，再Start CLI Session。安装插件的7个Python文件必须与匹配快照一致。
4. 按[技能安装说明](docs/SKILLS.md)安装同级技能目录，已有同名目录会拒绝复制，不覆盖个人技能。

后台最小示例和环境变量见[英文快速开始](README.md#first-background-run)。`geometry describe`发现当前合同；正式调用指定独立作业目录，复杂请求用UTF-8 JSON，全局参数放在子命令前。现有工程声明源及资源SHA；新工程示例确无外部资源，不能将空数组套到有依赖的工程。

## 能力与边界

原生JSON图机制、接口、链接、嵌套、静态几何与Repeat；受管核心/外部用户区隔离、兼容参数保留、不兼容停止、已有本地图接管、显式共享、同工程逐目标成败和中间观察。当前会话采用capture→后台验证及独立重开→基线核对→apply，保护未保存编辑和外部变化。

螺旋楼梯、S形护栏、草石散布用于验证跨案例能力和参数变化，技术展示已有用户认可。原生节点发现、工具机制、具体效果及用户质量分别判定；Simulation/Bake、完整动画、跨文件/平台与通用提速尚未保证，详见[验收与未验范围](docs/VALIDATION.md)及[完整几何合同](docs/cli/几何节点工作流.md)。

本次是新仓库整理与公开发布：144个运行模块及已验插件ZIP原样保持，无子模块、运行架构重构或软件升版。匹配CLI快照供几何工作流使用，其他CLI领域仍有各自依赖，不能当成所有领域的完整分发。本次不修改原blenderctl仓库、个人技能或生产工程，不发布私有Wiki/WM/配置/资产和原审计目录。
