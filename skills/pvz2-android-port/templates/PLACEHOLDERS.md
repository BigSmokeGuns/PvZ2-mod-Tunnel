# README 模板占位符

`README.template.md` / `README.zh-CN.template.md` 使用 `{{NAME}}` 形式的占位符。
流水线在 S4 用 S0 的答案替换它们；**替换完不要留下任何 `{{...}}`**。

| 占位符 | 来源 | 说明 |
|---|---|---|
| `{{MOD_NAME}}` | Q1 问用户 | 改版显示名（如 `MYTH`、`Thyme`、`Reflourished`） |
| `{{MOD_NAME_URI}}` | 同上，URL 编码 | 徽章里的空格写成 `%20` |
| `{{MOD_AUTHOR}}` | **Q1 问用户** | mod 原作者；多人用「A、B、C」 |
| `{{HOST_AUTHOR}}` | 移植者 | 本次移植的作者 / 账号 |
| `{{REPO_URL}}` | Q5 | 移植仓库地址 |
| `{{REPO_SLUG}}` | Q5 | `owner/name` |
| `{{GAME_VERSION}}` | S0 | 游戏版本 `versionName`（如 `1.0.myt`） |
| `{{APP_VERSION}}` | VERSION | 移植 app 版本（如 `0.1.0`） |
| `{{PLATFORMS}}` | Q3 | `iPhone, iPad and Windows` / `Windows` |
| `{{INCLUDE_GAME_FILES}}` | S0 交付规范 | 正式发布填 false，渲染器输出 no；自用 Full 例外按用户明确要求 |
| `{{APP_FILES_NOTE}}` | S0/S4 | Slim 导入说明，双语；自用 Full 文档按实际形态 |
| `{{INSTALL_STEPS}}` | Q2/Q3/S4 | 双平台完整安装步骤、文件名/版本/大小、按键与存档，未交付平台标注待完成 |
| `{{BUILD_STEPS}}` | — | 构建命令（`./build.sh ... --slim` 等） |
| `{{LICENSE}}` | 上游 | `GPL-2.0` 或 `MIT` 等 |
| `{{WORKFLOW_NAME}}` | — | 主工作流文件名（如 `myth.yml`） |


## 新占位符及现有渲染器兼容约定

现有 render-readme.py 会直接保留 answers.json 的原始键值，因此以下大写键可直接填入 JSON，无需改动脚本；所有新键必须提供，且无头图时 BANNER 为空字符串。

| 占位符 | 来源 | 值 |
|---|---|---|
| `{{BANNER}}` | Q4 | 例如 `<p align="center"><img src="title.png" alt="PvZ2" width="100%"></p>`；没有头图填空。 |
| `{{COMMUNITY_EN}}` | Q2 | 官方 Discord/QQ 群、可验证的作者主页或官方公告；无法核实则写待确认。 |
| `{{COMMUNITY_ZH}}` | Q2 | 同上，中文短句。 |
| `{{STATUS_EN}}` / `{{STATUS_ZH}}` | S3/S6 | 真实构建、实跑、真机状态，区分待完成。 |
| `{{APP_FILES_NOTE_ZH}}`、`{{INSTALL_STEPS_ZH}}`、`{{BUILD_STEPS_ZH}}` | S4 | 对应中文内容，以现有小写 answers 键传入。 |

`install_steps` 与 `install_steps_zh` 从真实 game json 及 S3/S6 证据生成，包含以下同一顺序：

1. 顶部模板已固定显示 Q2 官方获取渠道，后续说明游戏版本、APK 和 OBB 实际大小及文件名要求。
2. Windows x64：下载并解压同版本 zip → 打开 PvZ2 <改版名> Settings.exe 的文件页导入 APK/OBB（也可手动置于 Game/ 下实际配置文件名）→ 启动并等待首启重编译 → 默认键位、日志及存档路径；说明「游戏」页的指针显示选中植物与十字标记亮度（默认 45%，可调 0–100%），鼠标或快捷键选卡后移动到合法草坪格。中英均据实际验收状态填写（R69）。
3. iPhone/iPad：下载同版本 IPA → 侧载签名安装 → 首启按提示依次导入 APK/OBB（严格校验）或使用文件 App/Finder 路径 → 启动与日志说明。

下载页/仓库未创建时，使用本地交付说明，避免伪造链接；需要联网的模板徽章及链接按实际仓库是否存在选择生成或删除。中英 Status、平台、署名、头图、渠道和安装内容保持一致。
