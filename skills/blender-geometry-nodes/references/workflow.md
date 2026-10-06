# 设计、编辑与执行

## 几何关系与字段

沿几何流和字段流分别定位问题。字段是延迟逐元素计算，必须说明消费节点、几何组件、属性域、坐标空间和求值帧；Position/Index 脱离上下文不能代表实际结果。属性检查同时记录名称、数据类型、域与元素数。Capture 的位置决定保留哪个时刻的值；跨独立几何的数据应显式采样。域转换尤其是布尔选择不能一概按平均理解。

实例保留与实现化根据下游需要选择；实例域与被实例化几何的点域分别检查。修改引用源可能影响多个实例或对象，不能只统计 mesh 顶点判断最终数量。曲线处理核对样条、长度/采样方式、方向与截面；路径参数变化需要实际更新生成物。

Repeat 是一次求值内反馈，不是 Simulation。核对初始状态、输入/输出配对、状态项、迭代次数、每轮反馈和最终状态；动态接口改变后重读真实 socket。指定中间轮只能在实际工具支持并运行观察后声称可见。Simulation、Bake 与完整动画是本阶段后续范围。

## 稳定身份与迁移

节点用持久逻辑 ID、真实 bl_idname 与引用定位；socket 先用实际 identifier，显示名只作唯一匹配的后备，不猜序号或重复名称。接口默认值、节点默认值、modifier 实例值是三种状态。新增多输入链接的顺序要保留；单输入替换明确指出旧连接的处理。

受管核心更新先在隔离副本准备，兼容按持久参数 key、方向、真实类型、单位及语义判断。保留稳定 wrapper 的外部连线与用户组；递归核对受管嵌套引用，用户组默认不编辑。参数删除、类型或含义变化不得靠同名强行迁移。核心指纹与当前状态核对后才按明确授权覆盖内部手改；具体请求字段以已发布合同为准。

## 两入口与多目标

后台从保存文件或明确快照执行，保护输入 SHA 和资源，结果保存独立候选。当前会话先核对会话身份、场景/视图层/帧及未保存编辑，留可恢复检查点，再交接明确快照；后台验证后重新核对会话与目标基线，将已验变更应用到指定目标。外部变化时停止旧候选应用并重新取证。

同工程批次每个目标独立提交或回退，失败目标保持旧状态，其他独立目标继续；报告部分成功及恢复入口。共享组更新需列出消费者影响，不把隔离默认扩大成禁止显式共享。跨文件批量属于后续范围。

执行合同见匹配checkout的 `docs/cli/几何节点工作流.md`（checkout由BLENDERCTL_ROOT定位），实际Schema由describe发现。run.params需要resources和manifest；现有文件还要file/expected_sha256，新建仅在明确initial_scene时省略源。manifest提供context及targets，build/update选recipe或graph，parameters只改实例输入，adopt指名source_group。一个物理object/modifier每批只能出现一次。

静态原生Import文件socket必须绝对、未连线、已声明SHA；linked、`//`相对节点路径和动态路径明确拒绝。资源空数组只能在确无外部依赖时使用。保存禁relative_remap；报告记录ID路径规范化和零用户fake-user保留，原文件不保存覆写。

当前会话使用任务拥有的session队列：capture返回完整快照/manifest/resources/baseline，原样提交后台run；apply提供同一baseline及candidate/report的file/expected_sha256。报告、独立重开、源码构建和当前基线必须一致；pending保留request_id后查询，不能重提交动作。源码变更后重新加载实际实现、重新capture/验证，不改旧SHA。

正常安装使用Geometry侧栏Start CLI Session：CLI directory选择项目tools/blenderctl绝对目录，New queue选择新独立绝对目录；窗口字段不改全局preferences。安装副本与所选CLI的addon .py须逐SHA一致，加载模块来源及队列启动身份固定。只有版本/来源匹配的队列才可交接；不把源码相邻目录默认定位用于安装位置。

apply的status=applied仅表示交接动作已处理，另读outcome与逐目标passed/rolled_back。Material/Object/Collection等引用通过候选linked prototype准确来源映射，GROUP保留候选图；不能剥自动后缀猜原件，也不能凭reuse_local_id宣称复用。新建与既有目标都恢复参数模式再验指纹及求值；未验证真外部库/新增Mesh材质槽分支应保留边界。

长任务沿用公共 `--async request`、`job wait --wait-seconds 30`、`job cancel`。恢复为原run参数加resume.file/expected_sha256，保持manifest、源/资源、构建和实现身份；检查点从完整目标续起，不承诺原生节点内部续算。完整结果留盘，几何入口尚无材质式--compact投影。
