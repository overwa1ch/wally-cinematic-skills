# 跨模块产物兼容性核对与修订路由（Artifact Compatibility Review）

在跨模块拼接已有专业产物、进入 Gate 2 提交生成前核对、或某环节修订波及下游产物时读取本文件。

## 1. 审阅现有证据

- 核清本次涉及的场次／镜头范围、各产物当前有效版本，以及 [requirements-ledger.md](requirements-ledger.md) 中全部相关 `生效中` 条目。
- 仅依据现有材料核对共享故事事实、人物与物品身份、服装／道具固定位置、画面左右朝向、空间关系、动作因果与先后顺序、锁定台词原文、时长节拍及适用的全局风格或声音决定。
- **跨模块引用与资产 ID 1:1 映射核对**：核对提示词与实际绑定素材一一对应，不遗漏或张冠李戴：
  - `wally-cinematic-asset-designer` 资产编号：`Cxx`（基础角色）、`Cxx-ref`（可选动态角色参考）、`Gxx`（匿名群体）、`CSxx`（角色比例）、`Pxx`（基础道具／商品）、`Pxx-state`（道具状态）、`Sxx`（地点参考）、`WBxx`（本地 3D 白模参考）。
  - `wally-cinematic-camera-designer` 规范句柄：`@UPPER_SNAKE_CASE`（如 `@MARA`、`@KNIFE`、`@BEDROOM_DAY`）在 `REFERENCE:` 中与上列具体资产及平台绑定素材建立 1:1 映射；保留已确认名称与目标平台引用语法，手打标签不等于完成素材绑定。
- 接受场景散文、表格、导演脚本、人物表演稿、10 段式 `wally-cinematic-camera-designer` 提示词等合法专家格式，绝不强制要求固定静态分镜表或每镜必绑首尾帧；省略可选字段或排版不同不构成冲突。
- 严格保留用户既有批准状态，独立记录已交付、已实测、盲审结论与用户拍板。

## 2. 视觉风格交接映射

将 `wally-cinematic-visual-style-extractor` 的产出向视觉下游交接时，遵守目标工种的落位规则：

- **交接给 `wally-cinematic-asset-designer`**：若生图已绑定风格参考图，省略重复的文字风格段；`Cxx`、`Gxx`、`CSxx` 设定页不加戏剧化风格块，仅在单幅效果图、地点参考（`Sxx`）或明确需要材质／影调承接的资产中按需映射。
- **交接给 `wally-cinematic-camera-designer`**：将提取出的风格规则按职责拆分写入 `STYLE:`（总体成像定位、介质、整体配色与颗粒）、`LIGHT:`（具体光源、方向、软硬与色温）与 `THE SHOT:`（本镜可读的材质物理质感与环境反应），避免跨段落重复同一描述。

## 3. 输出冲突结论与专家修订路由

明确说明现有产物能否支撑下一步；对每处实质冲突，指出冲突双方原文／资产及违背的 `REQ-XXX`、说明实际后果，并将定向修订派回（或在降级模式下提供可复制请求交给）对应专业 Skill：

- 故事支点或万字纲 → `wally-cinematic-story-idea-generator`
- 剧作结构、场次逻辑、原创对白或旁白措辞 → `wally-cinematic-screenplay-writer`
- 分镜脚本、按分镜制作／修订本地 3D 白模预演、场景布局 SVG、按需独立提示词污染检查 → `wally-cinematic-storyboard-designer`
- 可复用图片资产（`Cxx`、`Gxx`、`CSxx`、`Pxx`、`Pxx-state`、`Sxx`）、可选双格动态角色参考（`Cxx-ref`）、白模视觉与颜色规范（`WBxx`） → `wally-cinematic-asset-designer`
- 人物意图、策略、互动、逐拍表演与对白说话方式 → `wally-cinematic-performance-designer`
- 摄影、运镜、2.39:1 变形光学、灯光、场内声学空间、10 段式最终视频提示词组装、参考绑定与回片审查 → `wally-cinematic-camera-designer`
- 视觉风格识别、提取、`Keep/Avoid` 规则与迁移验证 → `wally-cinematic-visual-style-extractor`
- 后期音效点位设计、选声试配、同期声错位修复及两段配乐衔接／强弱拍转场 → `wally-cinematic-sound-designer`

兼容性审阅结论须与原产物分离保存。总导演中枢不静默改写专家交付物、锁定台词或参考命名，统一交回责任专业 Skill 按其自身契约修订（由盲审关卡触发时走 1 次自动返工 + 复查闭环）。
