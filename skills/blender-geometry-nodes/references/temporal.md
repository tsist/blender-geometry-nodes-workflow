# 受管时序与磁盘缓存

节点树包含跨帧模拟（`Simulation`）或显式缓存（`Bake`）时，用本参考的受管时序流程生成独占固化磁盘缓存、绑定回执，并完成冷重开与乱序帧核验。

## 一、声明时序图与缓存清单

时序请求统一走 UTF-8 JSON `request` 入口，清单使用 `"schema_version": "1.1"`，把节点树里的区域和顶层帧域一次写明。

### 1. 在 `graph` 中声明区域与节点

- **`simulation_zones`**：每个模拟区写清 `input`、`output` 两个稳定节点 ID，以及 `items` 的 `name`、`type` 和可选 `attribute_domain`。
- **`bake_nodes`**：每个显式 Bake 节点写清 `node` 稳定 ID 和 `items`（含 `name`、`type`，按需填 `attribute_domain` 与 `is_attribute`）。
- **明确两类缓存的分工**：`SIMULATION` 存跨帧累积状态，`BAKE` 存节点树某处中间结果。二者在同一修改器里独立记录 `bake_id`、目录和校验和。
- **把待查字段写到输出属性**：需要核对某帧的动态字段（例如粒子速度、年龄或密度）时，把字段显式存成最终几何上的命名属性，在代表观察帧上直接读回。

### 2. 在清单顶层声明 `temporal`

```json
"temporal": {
  "frame_start": 1,
  "frame_end": 120,
  "fps": 24,
  "observe_frames": [1, 24, 60, 96, 120],
  "storage": "DISK",
  "max_frames": 120,
  "bakes": [
    {"target": "particles", "node": "sim_out", "kind": "SIMULATION"},
    {"target": "particles", "node": "bake_mid", "kind": "BAKE"}
  ]
}
```

- `frame_start` 和 `frame_end` 给出有界帧域，`max_frames` 设成当前任务上限。
- `fps` 与源场景帧率保持一致，便于核对播放节奏。
- `observe_frames` 挑出起止帧和关键转折帧留完整样本，其余帧仍按顺序完整推进模拟状态。
- `bakes` 列出目标修改器下所有受管模拟区与显式 Bake；节点位于子组内时补充 `group_path`（稳定组节点 ID 数组）。
- `storage` 填 `"DISK"`，把缓存持久落盘到作业独占目录。

## 二、提交作业与分段等待

复杂时序请求写进独立的 UTF-8 JSON 文件，全局参数 `--jobs-dir`、`--compact`、`--async` 放在子命令前面。

```powershell
$ctl  = './blenderctl.ps1'
$jobs = 'work/audit/<batch>/'

# 同步运行短帧域（带精简摘要输出）
& $ctl --jobs-dir $jobs --compact request 'work/audit/<batch>/'

# 异步提交长帧域，再用同一 job_id 分段等待（单次上限 55 秒）
$sub = & $ctl --jobs-dir $jobs --async request 'work/audit/<batch>/' | ConvertFrom-Json
$jobId = $sub.job_id

& $ctl --jobs-dir $jobs --compact job wait $jobId --wait-seconds 30
& $ctl --jobs-dir $jobs --compact job status $jobId
& $ctl --jobs-dir $jobs --compact job result $jobId
```

- `--compact` 适用于 `geometry run`、`geometry inspect`、二者的 JSON `request` 以及 `job status`、`job result`、`job wait`，在终端直接给出状态、阶段、检查点和报告路径。
- 作业还在跑时沿用同一个 `$jobId` 继续调用 `job wait`，查看阶段进展；要查详细报错或逐帧数据时，顺着摘要给出的路径回读磁盘上的完整 `geometry-workflow-report.json`。

## 三、缓存回执、冷重开与私有读入

成功跑完 `geometry.run` 后，作业目录会产出工作候选 `.blend`、独占磁盘缓存目录和 `geometry-cache-manifest.json`（即 `cache_manifest`）。

回执绑定了候选 SHA256、当前 Blender 构建、实现指纹、帧域与 `fps`、目标修改器参数、各 `bake_id` 的元数据，以及缓存目录下每个文件的相对路径、大小和 SHA256。

### 用 `cache_manifest` 做只读核验

把回执描述符 `{"file": "<geometry-cache-manifest.json>", "expected_sha256": "<SHA>"}` 放进 `geometry.inspect` 请求的 `params.cache_manifest`，跑一次公共检查：

```powershell
& $ctl --jobs-dir $jobs --compact request 'work/audit/<batch>/'
```

核验报告里同时看清三项结果：

1. **`cache_validation`**：核对原回执清单、候选绑定、文件集合、字节大小与逐文件 SHA256 全部匹配。
2. **`cache_replay`**：在独立重开的 Blender 进程里打乱帧序回读缓存，确认随机跳帧也能拿到准确几何。
3. **`cache_read_snapshot`**：为避免 Windows 文件读锁干扰原生缓存冷读，公共宿主会从受校验句柄把缓存复制到本作业私有的 `geometry-cache-read-input` 目录，全部读取完成后复核私有副本和原始输入的 SHA256，末尾标记为 `revalidated_after_inspect`（下游渲染作业则标记为 `revalidated_after_render`）。

全场景所有对象的几何节点修改器及其嵌套节点组都会纳入绑定森林检查，保持每个动态修改器都有对应回执覆盖。

## 四、修改参数、中断重试与搬目录交接

- **更新已烘焙的图或参数**：在新作业提交更新请求。工作流会为带缓存的目标准备干净的 fresh 修改器，在首次求值前恢复参数、绑定状态并分配新的独占缓存目录；验证通过后再替换原修改器并保持修改器栈顺序与活动项。旧候选与旧缓存全程保持原样。若修改器上挂有无法自动迁移的驱动器或动作曲线，系统会停下来并保留原状态，先处理动画依赖再更新。
- **现场窗口捕获与写回**：通过 `geometry session` 对已有磁盘缓存做 `capture` 时，会话会读出完整缓存元数据与样本并绑定快照；后台验证通过再 `apply` 回窗口，在首次求值前配好新缓存并核对实测求值。
- **中断或取消后的重试**：作业取消或失败后，半成品缓存留作诊断排查。修正输入或参数后，从受保护源文件在新独占作业目录重新执行完整时序单元，得到全新的候选与 `cache_manifest`。
- **搬目录与交给渲染**：需要把工程和缓存迁移到新目录或交付给渲染部门时，连同 `.blend`、独占缓存目录和对应 `cache_manifest` 一并搬移，生成绑定新位置的回执后，在新根目录下脱离原路径跑一次公共 `geometry.inspect` 和代表帧渲染，确认重放与画面一致再放行。
