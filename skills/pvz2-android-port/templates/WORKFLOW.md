# GitHub 工作流与发布模板（S5/S6）

仓库 `.github/workflows/` 的实际文件名以目标工程为准。以下为示例骨架。

| 文件 | 作用 | 触发 |
|---|---|---|
| `check.yml` | `bash scripts/check-repo.sh`（一致性门禁） | push / PR |
| `<mod>.yml` | macOS runner 构建 iOS Slim IPA，上传 artifact | workflow_dispatch |
| `windows-<mod>.yml` | x64 交叉编译、Slim zip 打包、Windows 冒烟 | workflow_dispatch |
| `publish-ios.yml` | 将本次 iOS 产物汇入统一 `v<版本>` draft | workflow_dispatch |
| `angle-windows.yml` | ANGLE DLL（Windows zip 依赖时） | workflow_dispatch |

## 输入与顺序

- 默认双平台 Slim：iOS 加 `--slim`，Windows 便携包不附 APK/OBB。
- 使用 `build-inputs` 草稿 release 作 CI 输入时，用户须授权上传；APK 和 OBB 资产名采用 ASCII，分别与 game json 的 inputs 对应，CI 读取后即弃。游戏文件不入 Git。
- Q3 决定开发顺序，默认 iOS 优先。Windows 首次构建依赖 ANGLE 产物时先运行 ANGLE。
- Q5 已有仓库则核实 URL、分支、配置；创建时采用确认的归属、名称、可见性；不创建则本地交付，不执行远程操作。

## 正式 Release

任一平台完成更新后，从同一提交重新构建两平台，统一 VERSION 和 tag `v<版本>`。例如 0.2.0 的 Windows 和 IPA 均为新构建，即使只有 Windows 代码变动。

1. 两个工作流选择同一目标提交和版本，关闭单平台自动公开发布，先生成 artifact 或统一 draft。
2. 检查 Windows zip 内 Settings.exe 和游戏启动；实际进入关卡，分别验证键盘和鼠标选卡后的植物预览、草坪行列十字及亮度设置（R69）。iOS Slim 安装导入及真实运行，两个平台均通过 Skill 的 S6。
3. 校验 ZIP/IPA 文件名及包内版本、VERSION、tag、源提交一致。
4. 汇集恰好两个正式附件，保证无 APK/OBB；GitHub 自动生成的 source code 除外，CI 输入草稿独立管理。
5. Release Notes 中列出实际下载文件名、大小和链接，并使用 S6 完成状态决定是否发布。
6. 经发布授权、两个附件都齐全且已验收后公开同一个 draft，并核对真实页面。

| 平台 | 文件名示例 | 大小 |
|---|---|---|
| Windows x64 | PvZ2-<改版名>-<版本>-Windows-x64.zip | 回读实际资产大小 |
| iPhone/iPad | PvZ2-<改版名>-<版本>-iOS.ipa | 回读实际资产大小 |

独立 `windows-v*`、`ios-v*` 及不同平台版本号的旧做法已废弃。原历史 release 保留；本轮未齐时保持 draft 并报告待验证项。

## CI 重试

严格按 [SKILL.md 的 S3.2](../SKILL.md) 执行（第一轮 5 次失败→询问并等待 10 分钟→第二轮 5 次失败→等待 30 分钟→第三轮 5 次失败→停止报告）。明确要求挂机时每轮 5 次、失败间隔 10 分钟，持续至成功或用户停止。cancelled 且无失败步骤按基础设施失败计数，queued/in_progress 继续观察；记录全部工作流、run/attempt、时间、链接和日志尾部。

## README 与 About

S4 使用 `templates/render-readme.py <answers.json> <repo>` 生成互链双语 README。About 示例（按目标平台填写）：

```
PvZ2: {{MOD_NAME}} {{GAME_VERSION}} on {{PLATFORMS}} | Original mod: {{MOD_AUTHOR}} | Port: {{HOST_AUTHOR}}
```
