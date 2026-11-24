---
name: blender-geometry-nodes
description: 设计、编辑、检查与交付 Blender 几何节点系统和受管模拟烘焙缓存。需要反复改数量、沿路径排布、表面散布或做时序演化，并通过公共 CLI 或现场窗口协作时用它。
metadata:
  version: "1.0.0"
---

# Blender 几何节点

本技能负责制作可反复调参的程序化几何节点、受管模拟与烘焙缓存，属于[建模部门](https://github.com/tsist/blender-ai-workflow/blob/main/skills/blender-work-methodology/references/departments/modeling.md)。凡是后续要频繁改数量、改间距、沿曲线排布、在表面散布或做跨帧时序演化的结构，都用本技能把规则封装成清晰的修改器接口，再按需要派生给下游。

## 怎么做

### 第一步：先查接口，读清现有场景

动手前先查实时目录和参数规范，拿到最新子命令与字段定义，省去猜参数名的麻烦。

```powershell
$ctl = './blenderctl.ps1'

# 查看几何节点产品入口与可用动作
& $ctl discover --product geometry --actions

# 查看字段说明与分节 Schema（会直接输出，直接参考即可）
& $ctl geometry describe
& $ctl geometry describe --operation manifest --schema
& $ctl geometry describe --section targets
```

接手已有 `.blend` 时，先建独立批次目录，算出源文件 SHA256，用只读检查摸清对象名、修改器和现有节点接口。

```powershell
$batch = 'work/audit/<batch>/'
$jobs  = Join-Path $batch 'jobs'
New-Item -ItemType Directory -Path $jobs -Force | Out-Null

$src = '<PROJECT_ROOT>/work\fence\source.blend'
$sha = (Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash.ToLowerInvariant()

& $ctl --jobs-dir $jobs --compact geometry inspect $src --expected-sha256 $sha --resources '<PROJECT_ROOT>/work\fence\resources.json' --discover
```

### 第二步：搭好外层面板和受管核心

把每个程序化资产拆成稳定外层 `wrapper` 和可替换受管 `core`。外层负责公开参数、材质槽和手工微调区，核心负责按规则生成几何；以后升级逻辑时只换核心，外层连线和已调数值稳稳留住。

- **选对生成方式**：常见楼梯、路径护栏或表面散布直接选内置 `recipe`（`spiral_stair`、`curve_fence`、`surface_scatter`）；定制规则写纯 JSON `graph` 蓝图，定义 `interface`、`nodes`、`links` 和可选 `groups`、`repeat_zones`。
- **暴露清晰接口与材质槽**：把后续常改的数量、间距、高度、随机种子和材质引用都挂到 `interface`，配齐持久 `key`、类型、单位和范围。给修改器传常量或资源用 `parameters`，要在常量和命名属性之间切换时用 `parameter_bindings`（`VALUE` 或 `ATTRIBUTE`）。
- **在工作副本上提交修改**：新建目标用 `action: "build"`，升级核心用 `update`，只调数值用 `parameters`，接管已有本地节点组用 `adopt` 并指明 `source_group`。要覆盖手改过的核心时，先看差异报告，再传 `overwrite_core: true` 和当前 `expected_core_sha256`。多个对象共用同一套规则时，显式写 `share_with`。

```powershell
& $ctl --jobs-dir $jobs --compact geometry run `
  --manifest '<PROJECT_ROOT>/work\fence\manifest.json' `
  --resources '<PROJECT_ROOT>/work\fence\resources.json' `
  --file $src --expected-sha256 $sha
```

节点结构、属性域和跨目标隔离细则见[节点设计与执行](references/workflow.md)。

### 第三步：核对字段、实例与 Repeat 求值

跑完修改后，连同求值观察清单一起做只读检查，把静态节点连接和真实求值结果分开核实。

- **按上下文采样字段**：字段在消费节点处逐元素求值。写 `observations` 时同时写清 `node`、`socket`、`geometry_node`、`domain`（`POINT`、`EDGE`、`FACE`、`CORNER`、`CURVE`、`INSTANCE`）和 `attribute`，直接读取真实属性样本。
- **分开看实例和网格**：保留实例化能大幅省内存。检查散布或阵列结果时，直接核对实例数量与实例变换原点；下游需要合并网格时再显式实现化。
- **逐轮检查 Repeat**：在 `repeat_zones` 里配对声明 `input`、`output` 和 `items`，在 `observations` 里用 `repeat_zone` 和从零开始的 `iteration` 抽查指定轮次状态。
- **另渲一张图看造型**：`geometry inspect` 读取的是视口求值数据。定型前在清单里开启 `preview` 或另跑一次渲染，对照参数改动前后的实际画面确认轮廓和比例。

具体观察写法与验收项见[求值检查与验收](references/acceptance.md)。

### 第四步：做时序模拟与受管磁盘缓存

遇到跨帧演化、粒子累积或重计算中间结果，用受管时序流程把缓存固化到磁盘并绑定回执。

- **声明时序图和帧域**：清单使用 `"schema_version": "1.1"`，在 `graph` 中显式写齐 `simulation_zones` 和 `bake_nodes`，顶层 `temporal` 写清 `frame_start`、`frame_end`、`fps`、`observe_frames`、`storage: "DISK"` 和 `bakes`。
- **走 JSON 请求和有界等待**：复杂时序请求写进 UTF-8 JSON，配合 `--compact` 提交；耗时较长时加 `--async`，再用 `job wait --wait-seconds 30` 分段拿进度。
- **用回执做冷重开与乱序复查**：运行结束会产出独立磁盘缓存和 `geometry-cache-manifest.json`（`cache_manifest`）。接着把这份 `cache_manifest` 传给 `geometry.inspect`，核实 `cache_validation`、乱序帧重放 `cache_replay`、`cache_read_snapshot` 和独立进程冷重开全部通过。
- **保护旧缓存**：改参数或更新已烘焙节点树时，工作流会新建干净修改器并在首次求值前配置独占缓存，旧版本缓存原样留存。中断或取消后，从受保护源文件在新作业目录重新跑完整个时序单元。

完整请求写法、双缓存分工与搬目录读回见[受管时序与磁盘缓存](references/temporal.md)。

### 第五步：接手打开的 Blender 窗口

用户在界面里手调了节点或曲线时，通过显式会话队列捕获现场快照，在后台验证通过后再写回窗口。

- **接手已打开的窗口（`session-live`）**：在目标窗口的 Python Console 加入 `tools/geometry_session_host` 后调用 `live.attach(<新控制目录绝对路径>)`。在终端跑 `geometry session-live --operation status` 读出附接身份和上下文指纹，再用 `--operation start` 启动几何队列。捕获和应用都走 `geometry session`，收尾跑 `geometry session-live --operation stop` 关掉队列，原窗口和文档继续保持打开。
- **开独立窗口副本（`session-host`）**：从已保存 `.blend` 跑 `geometry session-host` 启动独立会话，从 `host-ready.json` 读 `session_id`。用 `geometry session --session-action capture` 取快照、`manifest`、`resources` 和 `baseline`，原样提交后台 `geometry run`，通过后带 `baseline`、`candidate` 和 `report` 跑 `geometry session --session-action apply`，确认 `status=applied` 且 `outcome=passed`，最后用 `--session-action stop` 关闭会话。

会话交接参数与回退细则见[节点设计与执行](references/workflow.md)。

## 交给下游

按消费部门的需要准备对应产物，主件始终保持可编辑：

- **交付可编辑主件**：给出最新工作副本路径、SHA256、对象与修改器名称清单、公开输入参数与材质槽说明、独立冷重开检查报告，以及参数扰动前后的对照预览图。
- **交 UV、材质或外部引擎**：从定稿主件另存一份派生静态网格副本（标明对应主件路径与参数值），跑 `& $ctl --jobs-dir $jobs --compact model inspect <副本> --expected-sha256 <SHA> --qa-profile game`（或 `render`）确认无硬阻塞项后，交给[blender-uv](https://github.com/tsist/blender-uv-workflow/blob/main/skills/blender-uv/SKILL.md)或[blender-material-authoring](../blender-material-authoring/SKILL.md)。
- **交灯光与动画批渲染**：把带受管缓存的工程副本、独占磁盘缓存目录和 `cache_manifest`（`geometry-cache-manifest.json` 及其 SHA256）打包交给[blender-render-batch](https://github.com/tsist/blender-render-batch/blob/main/skills/blender-render-batch/SKILL.md)，下游按回执冷开重放与渲染。
- **白模审看**：可复用资产在定稿前交给[blender-modeling-review](https://github.com/tsist/blender-modeling-review/blob/main/SKILL.md)对照参考单检查，并向用户展示控制参数变化效果与实体预览。

## 例子：做一套可调参数的曲线护栏并交下游展 UV

接到委托：「沿着 `work/plaza/path.blend` 里 12 米长的 S 形路径建一套 1 米高护栏，立柱间距和截面粗细后面还要按场景微调，定稿后交下游展 UV 上材质。」

1. **查入口与摸清源文件**：建批次目录 `work/audit/<batch>/`，算出 `path.blend` 的 SHA256，跑 `geometry inspect --discover --compact` 确认场景名 `Scene`、视图层 `ViewLayer` 和路径曲线对象 `FencePath`。
2. **搭建受管护栏主件**：写好 `manifest.json`，指定 `action: "build"`、`recipe: "curve_fence"`，把路径曲线、高度 `1.0`、立柱间距 `1.0`、扶手半径和金属材质槽暴露到外层 `wrapper` 修改器面板。跑 `geometry run --compact` 生成工作副本 `candidate.blend`。
3. **验证改参效果与求值**：再写一份 `action: "parameters"` 请求把间距改成 `0.8`、高度改成 `1.1`，开启 `preview` 跑通对照。用 `geometry inspect --observations` 核对立柱实例数量、实测总高度与路径贴合情况，独立冷重开复查通过。
4. **审看与派生交接**：把主件和两版参数对照预览交给白模审核及用户确认造型；定稿后从主件另存静态网格派生副本，跑 `model inspect --qa-profile game` 确认零硬阻塞，将主件、派生网格和检查报告一并交给 UV 与材质部门。

## 参考

- [节点设计与执行](references/workflow.md)
- [受管时序与磁盘缓存](references/temporal.md)
- [求值检查与验收](references/acceptance.md)
- [契约文档、Schema 与知识库索引](references/sources.md)
- 公共 CLI 调用与批次管理见 [blender-cli](../blender-cli/SKILL.md)；建模部门交接与审看节奏见[建模部门](https://github.com/tsist/blender-ai-workflow/blob/main/skills/blender-work-methodology/references/departments/modeling.md)。
