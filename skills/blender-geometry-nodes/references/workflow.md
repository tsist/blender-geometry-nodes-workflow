# 节点设计与执行

本参考说明怎么规划几何节点结构、暴露清晰接口、处理字段与实例关系，以及如何在后台作业与现场 Blender 窗口之间安全交接。

## 一、规划输入、规则与输出

动手搭图前，先拆清四件事：输入几何来自哪里、生成规则怎么变、哪些字段要在哪个域消费、下游要收什么输出。场景名、视图层、对象名和已有修改器都从 `geometry inspect --discover` 的实盘报告里直接读出来。

### 选内置配方还是自定义图

- **标准结构优先选内置 `recipe`**：`spiral_stair`、`curve_fence`、`surface_scatter` 已经自带参数交叉校验。内置配方长度单位用米、角度用弧度，保持场景单位缩放为 `1`。
- **定制规则写纯 JSON `graph`**：按 `geometry describe --section targets` 的规范提供 `id`、`interface`、`nodes`、`links`，按需要加 `groups`、`repeat_zones`、`simulation_zones` 或 `bake_nodes`。通用图保留 Blender 原生单位。

### 暴露稳定接口与材质槽

把节点系统分成外层 `wrapper` 和受管 `core` 两层：

- **外层 `wrapper` 给人和下游用**：挂所有公开参数、材质槽和外部手工修饰节点。下游动画、材质或人工调整都连在外层。
- **内层 `core` 放程序化逻辑**：由 `build` 或 `update` 整体重建。只要接口的 `key`、`direction`、`type`、`unit` 和 `semantic` 保持兼容，更新核心后外层连线和当前参数值自动留住。
- **按真实身份定位节点和端口**：节点靠持久逻辑 `id` 和真实 `bl_idname` 定位，端口优先用真实 `identifier`。多输入端口按 `links` 列表从上到下的顺序连接。
- **区分三种参数状态**：接口默认值、节点默认值和修改器实例值各自独立。修改器实例参数用 `parameters` 传常量或资源引用；要在常量和上游命名属性间切换时，用 `parameter_bindings` 写 `{"type": "ATTRIBUTE", "attribute_name": "<属性名>"}` 或 `{"type": "VALUE", "value": <数值>}`，同一个键选一种写法。

### 更新、接管与共享规则

- **覆盖手改核心先看差异**：核心被手工改动后指纹会变化。先读 `inspect` 报告里的 `core_diff` 核对改了哪些节点和连线，确认需要替换后，在目标里写 `overwrite_core: true` 和当前 `expected_core_sha256` 再提交。
- **参数不兼容时停下做迁移**：删减接口或改数据类型、语义时，工作流会停住该目标并保留原绑定，读错误报告里的冲突项规划迁移后再更新。
- **接管已有节点组用 `adopt`**：显式指定 `source_group`，工作流会递归隔离复制本地节点组，原节点组保持完好。
- **隔离为默认，共享显式声明**：每个目标默认拥有独立受管核心，改动互串风险清零。多个对象确定共用一套规则时，在后续目标里写 `share_with: "<已成功目标的 id>"`，各对象仍保持独立的修改器数值和外层。

## 二、处理字段、实例、曲线与 Repeat

排查节点问题时，把几何流和字段流分开追查。

- **字段跟着上下文走**：`Position`、`Index` 或自定义属性都在消费节点处按当前几何组件、属性域、坐标空间和帧号求值。需要把当前步骤的值留给后面用时，在对应位置插 `Capture Attribute`；跨独立几何取数据时显式使用采样节点。记录属性时写清名称、类型、域和元素数。
- **按用途决定保留实例还是实现化**：散布草木、护栏立柱和重复螺栓优先保持实例化，检查实例域与实例变换原点；下游需要合并展 UV、做布尔或导出单个网格时，再在末尾或派生副本里执行 `Realize Instances`。
- **曲线生成核对采样和朝向**：检查样条类型、按长度还是按数量重采样、切线与法线朝向以及截面方向，确认拉动路径控制点或改间距参数后生成物同步更新。
- **Repeat 管单帧内循环反馈**：核对初始状态、输入输出配对、`repeat_zones.items` 状态项和迭代次数。调整动态接口后重读真实端口，再用观察清单抽查指定轮次。跨帧演化交给[受管时序与磁盘缓存](temporal.md)。

## 三、资源声明与工作副本保存

- **显式列出外部依赖**：在 `resources` 里逐一填写外部文件的绝对路径和 SHA256（确认完全无外部文件依赖时传空数组 `[]`）。原生几何导入节点的文件路径写成静态绝对路径并纳入 `resources`。
- **原文件留作对照**：每次 `geometry run` 都在作业目录输出新工作候选，并将已检查的外部路径规范化为绝对路径。为了保证回退与独立重开完好，零用户数据块会自动标记 fake user 并在报告 `retained_ids` 里记明前后状态。
- **同批多目标各自独立**：同一个物理对象加修改器在一份清单里出现一次。单个目标失败会自动回退到旧状态，其余独立目标继续完成，报告逐个给出 `passed` 或 `rolled_back`。

## 四、现场窗口与独立会话交接

当用户在打开的 Blender 窗口里做了未保存手调，或需要把后台验证好的节点写回现场时，按以下两条路径接手。

### 路径 A：接手已打开的 Blender 窗口（`session-live`）

1. 在该 Blender 窗口的 Python Console 把项目 `tools/geometry_session_host` 加入模块路径，调用 `live.attach('<新控制目录绝对路径>')`。
2. 在终端查看附接身份和当前上下文指纹，再启动几何队列：

```powershell
$ctl = './blenderctl.ps1'
$liveDir  = 'work/audit/<batch>/'
$queueDir = 'work/audit/<batch>/'
$attachId = (Get-Content -Raw (Join-Path $liveDir 'attach.json') | ConvertFrom-Json).attach_id

# 读取当前窗口上下文指纹
$st = & $ctl geometry session-live --session-dir $liveDir --attach-id $attachId --operation status | ConvertFrom-Json
$ctxHash = $st.data.context_sha256

# 启动受管几何队列
$started = & $ctl geometry session-live --session-dir $liveDir --attach-id $attachId --operation start --expected-context $ctxHash --queue-dir $queueDir --wait-seconds 15 | ConvertFrom-Json
$geoId = $started.data.geometry_id
```

3. 通过 `geometry session` 在 `$queueDir` 执行 `capture`、后台 `geometry run` 和 `apply`（见下方交接步骤）。
4. 完成后运行 `geometry session-live --session-dir $liveDir --attach-id $attachId --operation stop --geometry-id $geoId --wait-seconds 15` 停掉队列，Blender 窗口和当前文档保持打开。等待超时返回 `pending` 时，带着原 `--request-id` 用 `--operation result` 取回原结果。

### 路径 B：从保存文件开独立会话（`session-host`）

在第一个终端前台启动独立工作副本会话，在第二个终端读写队列：

```powershell
# 终端 1：启动独立会话宿主
& './blenderctl.ps1' geometry session-host --file $src --expected-sha256 $sha --session-dir $queueDir
```

```powershell
# 终端 2：读取 session_id，捕获、后台运行、写回并停止
$ctl = './blenderctl.ps1'
$sessionId = (Get-Content -Raw (Join-Path $queueDir 'host-ready.json') | ConvertFrom-Json).session_id

# 1. 捕获现场快照、manifest、resources 与 baseline
& $ctl geometry session --session-dir $queueDir --session-id $sessionId --session-action capture --payload '<LOCAL_PATH>/work\capture.json' --wait-seconds 15

# 2. 用捕获返回的快照路径、SHA256 与资源运行后台 geometry run（此处省略）

# 3. 验证通过后，带着 baseline、candidate 与 report 描述符写回现场
& $ctl geometry session --session-dir $queueDir --session-id $sessionId --session-action apply --payload '<LOCAL_PATH>/work\apply.json' --wait-seconds 15

# 4. 核对回执 status=applied 且 outcome=passed，再停止宿主
& $ctl geometry session --session-dir $queueDir --session-id $sessionId --session-action stop --wait-seconds 15
```

- 交接期间如果窗口现场发生了新的外部手调，`apply` 会按整场景 `baseline` 自动拦截旧候选；重新 `capture` 取最新快照后再跑一次即可。
- `apply` 返回 `pending` 时保留 `request_id`，用 `--request-id` 查询原结果。
- 耗时较长的非时序后台作业需要续跑时，把原 `geometry run` 参数加上 `--resume <geometry-progress.json> --resume-sha256 <SHA>`，新作业会跳过已完成目标并接着跑剩余目标。
