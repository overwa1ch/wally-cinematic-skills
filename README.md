# Wally Cinematic Skills

**把剧本、参考图或已有镜头稿交给 Wally，就能从当前进度继续。** Wally 可以和你讨论一场戏，也可以直接交付一份把摄影、表演和声音放在同一条时间线上的视频提示词。

> Wally，门一开，她看见等了很久的人。先聊聊怎么拍，让观众比她晚一拍认出对方。

> $wally-cinematic-video-prompt，只改第 3 镜。她认出对方以后先收住笑，再开口。保留台词、机位和原时码。

> Wally，检查这两镜的衔接。告诉我动作、运镜和声音分别接在哪里，先保留原稿。

[导演入口](wally-cinematic-helper/SKILL.md) · [视频提示词](wally-cinematic-video-prompt/SKILL.md) · [版本记录](CHANGELOG.md)

## 安装和升级

将需要的完整目录放进目标项目的 `.agents/skills/`，然后在项目里开一个新任务。只装 `wally-cinematic-helper` 就可以让导演写稿。只需要视频提示词时，可以单独装 `wally-cinematic-video-prompt`。使用其他专业入口时安装对应目录。

从已解压的发行包或仓库根目录运行以下命令，首次安装全部入口。将 `project` 换成目标项目路径。

```bash
project="/path/to/your/project"
mkdir -p "$project/.agents/skills"
cp -R wally-cinematic-* "$project/.agents/skills/"
```

也可用 `git clone https://github.com/overwa1ch/wally-cinematic-skills.git` 获取源码。

升级时先保留自定义修改，将项目里的旧版目录移到技能目录之外，再复制新版完整目录。这样旧的工作流文件不会留在新版中。历史版本里的独立分镜、动作和打斗入口已退役。旧项目仍可直接点名 Camera 和 Performance。

所有入口都需要明确点名。普通创作请求按常规方式处理。支持显示名的宿主可以用 `Wally`，按技术名调用时用 `$wally-cinematic-helper`。只点名单项技能时，直接由该技能处理。

## 当前模块

七项功能和两个兼容入口可独立安装。

| Skill | 版本 | 用途 |
| --- | --- | --- |
| `wally-cinematic-helper` | V6.0 | 接续项目，讨论导演构思，整合创作决定，交付稿件和核对结果。 |
| `wally-cinematic-video-prompt` | V1.0 | 设计镜头与表演，写整稿或局部修订，检查文字和回片。 |
| `wally-cinematic-story-idea-generator` | V1.2 | 提炼故事支点，用四幕和十个事件序列展开长纲。 |
| `wally-cinematic-screenplay-writer` | V2.4 | 设计人物、结构和场景，创作或修改对白、旁白。 |
| `wally-cinematic-asset-designer` | V3.19 | 制作角色与声音（`Cxx`/`Gxx`/`VOxx`/`Cxx-ref`）、地点（`Sxx`）、道具（`Pxx`/`Pxx-ref`）、本地三维白模预演（`WBxx`）与单幅效果图。 |
| `wally-cinematic-visual-style-extractor` | V1.7 | 提取有画面依据的风格特征，说明怎样迁移到新素材。 |
| `wally-cinematic-sound-designer` | V1.0 | 设计后期音效，试配声音，调整声画同步和音乐衔接。 |
| `wally-cinematic-camera-designer` | V1.6 | 兼容原摄影名称，使用统一视频提示词方法。 |
| `wally-cinematic-performance-designer` | V1.1 | 兼容原表演名称，使用统一视频提示词方法。 |

## 交付方式

- **讨论和试稿**　先说清人物的意图和观众何时看见或听见什么。另试一版时单独保留，采纳其中一处时只合入这一处。
- **完整提示词**　[交付约定](wally-cinematic-video-prompt/references/contract.md)沿用十段式，按需选用 `REFERENCE`、`FORMAT`、`STYLE`、`CAMERA`、`ACTING TASKS`、`THE SHOT`、`SPOKEN LINE`、`LIGHT`、`AUDIO` 和 `NEGATIVE`。用户指定的格式优先。画幅和成像风格按项目选择。
- **局部修订**　保留原稿格式、镜号、时码精度和已定台词。某一镜的焦段仅约束该镜。动作和回应写进对应时间段，保留跨镜对白、画外声和反应时机。
- **素材和白模**　人物、场景与道具参考定外观与结构，角色声音（`VOxx`）按需锁音色。[白模](wally-cinematic-asset-designer/types/whitebox-video.md)用于验证位移、空间、调度、构图和运镜。参考与新要求有差异时，按新要求写，差异放在提示词外。
- **检查与生成**　只要求检查时保留原稿。看回片时对照画面和原声，说明实际核验范围。付费操作须在明确授权的范围内执行。创作取舍由用户确认。

## 按需查阅

- [专业分工与素材](wally-cinematic-helper/references/workflow-guide.md)和[画布、声音与交付](wally-cinematic-helper/references/production.md)说明如何沿用项目决定、绑定素材和核对导出。
- [摄影设计](wally-cinematic-video-prompt/references/camera-craft.md)、[表演方法](wally-cinematic-video-prompt/references/acting-method.md)、[台词执行](wally-cinematic-video-prompt/references/spoken-line.md)和[回片审查](wally-cinematic-video-prompt/references/review.md)分别处理具体问题。
- 编剧按任务选用[创意工具包](wally-cinematic-screenplay-writer/references/ideation-toolkit.md)、[跨体裁借鉴](wally-cinematic-screenplay-writer/references/cross-format-borrowing.md)和[记忆检查点](wally-cinematic-screenplay-writer/references/memory-checkpoints.md)。
- 资产按角色与生物（`Cxx`、`Gxx`、`VOxx`、`Cxx-ref`）、场景与空间（`Sxx`）、道具（`Pxx`、`Pxx-ref`）及场次预演与单帧（`WBxx`、单幅效果图）组织，跨镜持续状态统一按 `<主编号>_<状态>` 单列派生页。见[生图与归档](wally-cinematic-asset-designer/references/image-generation-execution.md)、[角色三栏布局图](wally-cinematic-asset-designer/assets/cxx-layout-board.png)、[角色声音](wally-cinematic-asset-designer/types/voxx.md)、[动态角色参考](wally-cinematic-asset-designer/types/dynamic-character-video.md)和[动态道具参考](wally-cinematic-asset-designer/types/pxx-ref.md)。
- [风格提取](wally-cinematic-visual-style-extractor/SKILL.md)把风格分别落实到成像、用光和镜头细节。[后期声音](wally-cinematic-sound-designer/SKILL.md)以实际时间线为准，附[音乐衔接工具](wally-cinematic-sound-designer/references/music-transition.md)。

## 源码维护

视频写稿方法以 `wally-cinematic-video-prompt/` 为准。修改后，从源码根目录运行下列命令。第一条同步导演、两个兼容入口和资产共用的写作规则。省略 `--write` 时仅检查差异。其余两条与 GitHub Actions 的验证步骤一致。

```bash
python scripts/sync_video_prompt.py --write
python scripts/validate_wally_cinematic_skills.py --skills-root .
python -m unittest discover -s tests -p 'test_*.py' -v
```

## 许可

本仓库是 Wally Cinematic Skills 的公开发布源。Wally 原创部分采用 [MIT](LICENSE)。第三方方法来源、CC0 音频素材和适用范围见[第三方声明](THIRD_PARTY_NOTICES.md)。
