# 观察与验收

## 实际观察

结构层检查节点类型、接口、动态 socket、多输入顺序、组引用与依赖；实例层检查公开参数读回、消费者和隔离；求值层分别记录原始与求值输出、实例、组件、域、边界及 VIEWPORT/RENDER 环境。

中间观察必须指明节点路径、geometry 或 field、组件、域与采样上下文。若通过评估副本重路由或捕获属性，确保原图不变且临时数据清理；有限样本不能证明全体属性或任意造型正确。实际入口不能观察的项目报 unsupported 或 not_run，不能拿静态 socket 默认值冒充字段结果。

当前observation使用group_path表示真实嵌套实例；repeat_zone为RepeatOutput节点id，iteration零基。字段同时指定geometry_node/geometry_socket及domain，原modifier参数模式需完整保留。实证楼梯轮1的level字段为2。VIEWPORT报告与实际RENDER图分开。Blender5.2.1 synthetic instances PointCloud的position RNA不可读，明确unsupported；实例原点由实际instance_transform.value.translation派生，不采内存异常值或扩大容差掩盖。

保存后由独立 Blender 进程重开，核对参数、接口、链接、共享及最终结果。视觉验收查看真实整体与必要局部预览，并比较参数扰动；FINISHED、非空输出、节点存在和插件注册均不单独构成通过。

## 本阶段案例与工具证据

按正式需求验证三个自建工程：

- 螺旋楼梯：中心柱、踏步、外侧立柱、连续扶手；16级、最高踏步上表面提升3m、踏步外缘直径2m、累计旋转360°。明确高度/级数分配及入口方向，扶手另计，同时报告整体外包尺寸；Repeat 必须参与实际反馈。
- 曲线护栏：约12m S形平面路径，高1m、间距1m，验证路径、间距、高度及截面的实际变化。
- 表面散布：自建草簇、石块和10m×10m起伏地表，验证密度、种子、尺寸与坡度限制，检查实例和实际属性域。

工具验收另覆盖兼容与不兼容迁移、核心手改提示、外部用户区保护、已有图复制/接管、嵌套隔离与显式共享、每目标部分成功、输入 SHA 冲突、取消恢复、GUI 未保存状态与外部变化检测。后台与当前会话分别通过，不能由一条入口的结果推断另一条。

记录 pass/fail/not_run/not_applicable、具体证据路径、版本及边界。资源/时间/调用次数和返工实测后才比较效率。交付源码、可安装包、公共合同、专用技能、三个可编辑工程及依赖、参数对比、预览和复现/恢复报告；安装或外部发布仍按当前授权处理。

## 技能本身

quick_validate只证明格式、命名和脚手架检查，链接存在只证明可找到文件。独立行为演练另保存现实请求/真实job/报告，评估入口发现、保护边界、真实观察及诚实交付；未完成演练不能因格式通过宣称技能验收。

原本机阶段已完成两入口及工具机器验收、独立非recipe Repeat图演练和三案例用户技术展示认可；公开范围见[验收说明](https://github.com/tsist/blender-geometry-nodes-workflow/blob/main/docs/VALIDATION.md)及[发布复验](https://github.com/tsist/blender-geometry-nodes-workflow/blob/main/docs/RELEASE_VERIFICATION.md)。私人审计/WM不随技能发布。原生360节点创建发现、未验功能、有限属性样本和资源采样的限制保持；历史缺失的原型关闭receipt及单独Start按钮视觉not_run不因用户认可变成passed。
