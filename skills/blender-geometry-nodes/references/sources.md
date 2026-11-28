# 契约文档、Schema 与知识库索引

需要核对底层 JSON 字段、插件契约或领域原理解析时，按下面路径直读；实时子命令与 Schema 结构优先运行 `blenderctl.ps1 discover --product geometry` 和 `blenderctl.ps1 geometry describe` 获取。

## 一、公共 CLI 合同与会话手册

- **几何节点工作流合同**：`<PROJECT_ROOT>/docs/cli/几何节点工作流.md`
- **现场会话与属性绑定交接**：`<PROJECT_ROOT>/docs/cli/workflows/session-and-preview.md`
- **插件契约定义**：`<PROJECT_ROOT>/tools/geometry_nodes_workflow_addon/contract.py`

## 二、JSON Schema 文件

- **运行请求**：`<PROJECT_ROOT>/docs/cli/schemas/geometry-run-request.schema.json`
- **检查请求**：`<PROJECT_ROOT>/docs/cli/schemas/geometry-inspect-request.schema.json`
- **工作流清单**：`<PROJECT_ROOT>/docs/cli/schemas/geometry-workflow-manifest.schema.json`
- **执行报告**：`<PROJECT_ROOT>/docs/cli/schemas/geometry-workflow-report.schema.json`
- **磁盘缓存回执**：`<PROJECT_ROOT>/docs/cli/schemas/geometry-cache-manifest.schema.json`
- **精简结果摘要**：`<PROJECT_ROOT>/docs/cli/schemas/geometry-compact-result.schema.json`

## 三、领域知识库（Wiki）

- **几何节点权威资料入口**：`<MEMORY_STORE>/wiki/references/blender-geometry-nodes-sources.md`
- **受管时序与磁盘缓存流程**：`<MEMORY_STORE>/wiki/procedures/blender-managed-geometry-temporal-cache-workflow.md`
- **Simulation 与 Bake 基础原理**：`<MEMORY_STORE>/wiki/concepts/blender-geometry-nodes-simulation-and-bake-foundations.md`

## 四、上下游协作技能

- [建模部门卡](../../blender-work-methodology/references/departments/modeling.md)
- [Blender CLI 调用手册](../../blender-cli/SKILL.md)
- [模型与资产审核](https://github.com/tsist/blender-modeling-review/blob/main/SKILL.md)
- [UV 展开与检查](https://github.com/tsist/blender-uv-workflow/blob/main/skills/blender-uv/SKILL.md)
- [材质制作与验证](../../blender-material-authoring/SKILL.md)
- [动画镜头批渲染](https://github.com/tsist/blender-render-batch/blob/main/skills/blender-render-batch/SKILL.md)
