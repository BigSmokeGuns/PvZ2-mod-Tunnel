# README 模板占位符

`README.template.md` / `README.zh-CN.template.md` 使用 `{{NAME}}` 形式的占位符。
流水线在 S4 用 S0 的答案替换它们；**替换完不要留下任何 `{{...}}`**。

| 占位符 | 来源 | 说明 |
|---|---|---|
| `{{MOD_NAME}}` | Q1 问用户 | 改版显示名（如 `MYTH`、`Thyme`、`Reflourished`） |
| `{{MOD_NAME_URI}}` | 同上，URL 编码 | 徽章里的空格写成 `%20` |
| `{{MOD_AUTHOR}}` | **Q1 问用户** | mod 原作者；多人用「A、B、C」 |
| `{{HOST_AUTHOR}}` | 移植者 | 本次移植的作者 / 账号 |
| `{{REPO_URL}}` | Q3 | 移植仓库地址 |
| `{{REPO_SLUG}}` | Q3 | `owner/name` |
| `{{GAME_VERSION}}` | S0 | 游戏版本 `versionName`（如 `1.0.myt`） |
| `{{APP_VERSION}}` | VERSION | 移植 app 版本（如 `0.1.0`） |
| `{{PLATFORMS}}` | S0 | `iPhone, iPad, Mac and Windows` / `Windows` |
| `{{INCLUDE_GAME_FILES}}` | **Q2 问用户** | `yes` / `no`（英文用 `yes`/`no`，中文用 `是`/`否`） |
| `{{APP_FILES_NOTE}}` | Q2 | 追加说明：slim 时写明「安装后需先在应用内导入你自己的 APK 和 OBB」；full 时写明包含游戏文件 |
| `{{INSTALL_STEPS}}` | Q2 | 安装步骤（slim 含应用内导入清单；full 直接开玩） |
| `{{BUILD_STEPS}}` | — | 构建命令（`./build.sh ... --slim` 等） |
| `{{LICENSE}}` | 上游 | `GPL-2.0` 或 `MIT` 等 |
| `{{WORKFLOW_NAME}}` | — | 主工作流文件名（如 `myth.yml`） |
