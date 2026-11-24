# 求值检查与验收

几何节点交付前，按「结构检查 → 求值观察 → 冷重开复查 → 画面确认」四层逐项过关，把技术数据和视觉效果都核实清楚。

## 一、分三层做只读检查

用 `geometry inspect --compact` 读取工作候选，分三层核对结果：

1. **结构层**：核对节点真实 `bl_idname`、公开接口 `interface`、动态端口、多输入连线顺序、嵌套组引用与外部 `resources` 清单。
2. **实例层**：核对修改器公开参数读回值、常量与命名属性绑定模式（`parameter_state`）、对象消费者的隔离或共享关系，以及零用户数据的 `retained_ids` 记录。
3. **求值层**：分别核对原始输入网格、修改器求值后的网格、实例列表、几何组件、属性域样本和整体外包尺寸。

## 二、写精准的 `observations` 观察清单

排查具体节点或抽查中间结果时，给 `geometry inspect` 传入 `--observations <observations.json>`（或写进 `geometry.inspect` / `geometry.run` 的 JSON 请求）。观察器会在隔离副本里重路由和捕获属性，原图和原修改器参数模式保持不变。

```json
[
  {
    "id": "first-tread",
    "object": "SpiralStair",
    "modifier": "Geometry Workflow",
    "node": "placed_tread",
    "socket": "Geometry",
    "repeat_zone": "repeat_out",
    "iteration": 0
  },
  {
    "id": "second-level",
    "object": "SpiralStair",
    "modifier": "Geometry Workflow",
    "node": "level",
    "socket": "Value",
    "geometry_node": "placed_tread",
    "repeat_zone": "repeat_out",
    "iteration": 1,
    "domain": "POINT",
    "type": "FLOAT",
    "attribute": "qa_level",
    "limit": 16
  }
]
```

写观察项时注意四点：

- **字段必须绑几何上下文**：查字段输出时同时填 `node`、`socket`、`geometry_node`（需要时加 `geometry_socket`）、`domain`、`type` 和 `attribute`，让观察器在真实几何上捕获样本。
- **嵌套与循环写清路径**：节点在子组内时填 `group_path`（稳定组节点 ID 数组）；查 `Repeat` 某一轮时填 `repeat_zone`（对应 `RepeatOutput` 节点 ID）和从零开始的 `iteration`。
- **控制采样量**：`limit` 取 `1` 到 `64`，挑有代表性的元素抽查。
- **按真实载体读实例原点**：实例位置直接从实例变换 `instance_transform` 的平移分量读取，实例数量看实例域条目数，把实例统计和网格顶点数分开记录。

## 三、冷重开与画面对照

- **另起进程冷重开**：每次 `geometry run` 都会由独立 Blender 进程重开候选，复核绑定、参数、非目标对象、真实几何和 `observations`；时序任务额外比对打乱帧序的缓存样本。看报告时同时核对 `status`、`finalization` 和 `independent_reopen` 均为 `passed`。
- **视口数据和渲染画面分开看**：`geometry inspect` 反映 `VIEWPORT` 视口求值。定型前开启 `preview`（最长边 2048 像素以内）或提交实际渲染，看整体与关键局部的 `RENDER` 画面。
- **做一次参数扰动对照**：改一到两个核心公开参数（如数量、间距、高度、随机种子或坡度上限），出前后两张同机位对照图，亲眼确认规则真的生效且零件无穿插、悬空或破面。

## 四、常见几何类型的核对重点

| 类型 | 重点核对项 |
| --- | --- |
| 阵列与 Repeat 结构（如楼梯） | 总高、级数、外径、旋转角和整体外包尺寸；首轮与中间轮 `Repeat` 状态；立柱、踏步与扶手衔接无穿帮 |
| 曲线路径排布（如护栏、管线） | 路径长度与重采样间距；拐弯处截面扭转与法线朝向；拖动曲线或改间距后对象同步更新 |
| 表面散布（如草簇、碎石） | 密度、随机种子、缩放区间与坡度遮罩；实例数量与实例原点贴地情况；地表属性域采样准确 |
| 时序模拟与烘焙（如粒子、生长） | 帧域与 `fps` 一致；首帧、中段转折帧和末帧都有观察样本；`cache_validation`、乱序 `cache_replay`、`cache_read_snapshot` 与代表帧重渲全部通过 |

## 五、下游交接前自检

- **交可编辑主件**：工作副本冷重开通过，公开输入和材质槽命名直观，原文件保持完好。
- **交派生固定网格**：从主件另存独立网格副本，标明来源主件和参数快照，跑 `model inspect --qa-profile game`（或 `render`）确认零负缩放、零空材质槽和正确法线，再交给 UV、材质或审核部门。
- **交时序缓存包**：工程副本、独占磁盘缓存目录与 `cache_manifest` 配套齐全，在新根目录跑通一次公共 `geometry.inspect` 与代表帧渲染后再交给灯光或渲染部门。
