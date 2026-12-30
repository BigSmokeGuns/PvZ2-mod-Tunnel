# PvZ2-mod-Tunnel

安卓《植物大战僵尸 2》改版 → iOS / Windows 移植的**经验沉淀与 Skill 定义**仓库。

本仓库不包含任何移植代码与游戏资源，只沉淀五类可复用资产：

1. **开发经验总结**——对 Thyme-Darwin（及其上游 Reflourished-Darwin）完整开发史、关键决策、技术难点与问题处理方式的结构化复盘，区分事实与推断，并声明资料缺失范围；
2. **移植 Skill 定义**——把上述经验固化为可挂载的 Skill（适用场景 / 核心能力 / 输入要求 / 输出规范 / 能力边界 / 验收清单）；
3. **用户要求总表**——Thyme 全过程中用户提出的全部要求（产品形态、命名、设置工具、发布、README 教程、协作方式），含验收标准与换改版复用清单；
4. **更新 Skill 定义**——将 AI 对话里经用户验收的改进持续沉淀为通用规则。
5. **改版移植更新 Skill**——将已有移植项目适配到新版 APK / OBB，完成兼容性验证与发布。

## 文档

| 文件 | 内容 |
|---|---|
| [docs/DEVELOPMENT-EXPERIENCE.md](docs/DEVELOPMENT-EXPERIENCE.md) | 项目目标与背景、架构/方案演进、关键决策、主要技术难点、问题处理方式、迭代过程、可复用经验与教训、事实/推断对照、缺失范围 |
| [skills/pvz2-android-port/SKILL.md](skills/pvz2-android-port/SKILL.md) | **可重复执行的移植流水线**（S0 信息收集 → S1 通用文件 → S2 配置 → S3 构建 → S4 文档 → S5 仓库创建 → S6 验收；每阶段有门禁）；末尾附「用户要求基线」压缩版 |
| [skills/pvz2-android-port/references/USER-REQUIREMENTS.md](skills/pvz2-android-port/references/USER-REQUIREMENTS.md) | 历次用户要求总表 R01–R69：用户要求原意 / 验收标准 / Thyme 落点 + 换改版的可复用验收清单 |
| [skills/pvz2-tunnel-update/SKILL.md](skills/pvz2-tunnel-update/SKILL.md) | **PvZ2-Tunnel-Update**：提取已验收对话需求、检测冲突、追加规则和需求编号、更新模板与版本 |
| [skills/pvz2-mod-update/SKILL.md](skills/pvz2-mod-update/SKILL.md) | **PvZ2-Mod-Update**：已有移植项目跟随安卓改版版本升级、Hook 重定位、测试、Slim 构建和发布 |
| [skills/pvz2-android-port/GENERIC-FILES.md](skills/pvz2-android-port/GENERIC-FILES.md) | 与具体 mod 无关的通用文件清单（约 75% 的文件），新改版先整体复用 |
| [skills/pvz2-android-port/templates/](skills/pvz2-android-port/templates/) | 模板：`game-json` / `hooks-json`、双语 README、占位符说明、README 渲染脚本、工作流说明 |

## 开工前五问（移植 Skill 强制门禁）

1. 改版原作者或团队是谁？
2. 官方 Discord 或 QQ 群是什么？没有可靠群组时使用作者主页或官方公告。
3. 需要移植到 iOS、Windows 还是两者？默认两者，iOS 优先。
4. 仓库头图文件在哪里？允许无头图。
5. 是否已有 GitHub 仓库？若有，提供链接；若没有，确认是否创建及私有/公共。

五问及条件追问全部确认后推进 S0–S6。正式发布采用 Slim；任一平台更新均统一升版、重新构建同版本双平台，并在一个 tag 下发布 Windows zip 与 iOS ipa 两个正式附件。

## 已有移植项目升级

安卓改版发布新版本时，提供新版 APK / OBB、现有移植仓库和目标分支，调用 `pvz2-mod-update`。它沿用现有平台及已确认配置，完成版本差异分析、适配、验收和发行。

## 持续更新 Skill

在首次移植成功后的原对话中，用户提出并验收新需求后，说「把刚才的修改写进 skill」「沉淀到 skill」或「更新移植 skill」，即可触发 PvZ2-Tunnel-Update。它将已验证改动抽象为通用规则，检测冲突、更新需求总表/版本及模板，并生成可审阅的 diff。

## 背景项目（事实来源）

| 仓库 | 角色 | 许可证 |
|---|---|---|
| [oenderg/Reflourished-Darwin](https://github.com/oenderg/Reflourished-Darwin) | 上游：完成 ELF→Mach-O 静态重链接 + Husk 派生运行时 + 驱动的"最难部分" | GPL-2.0 |
| [BigSmokeGuns/Thyme-Darwin](https://github.com/BigSmokeGuns/Thyme-Darwin) | Thyme 1.0.thy 的 iPhone/iPad/Mac/Windows 移植（本复盘对象） | GPL-2.0 |
| [BigSmokeGuns/PvZ2LegendEX-Darwin](https://github.com/BigSmokeGuns/PvZ2LegendEX-Darwin) | Windows 功能形态及安装体验基准 | GPL-2.0 |
| [BigSmokeGuns/Myth-Darwin](https://github.com/BigSmokeGuns/Myth-Darwin) | 混合型原生库适配、地址重定位与运行证据 | GPL-2.0 |
| BigSmokeGuns/Thyme-AT（私有） | 地址重定位工具 `tools/relocate/`、ADR、PORT-PLAN、guest-map 报告 | MIT |

## 资料范围声明

- 已核对：Thyme-Darwin 公开提交历史（`thyme-0.1.0` 分支 382 条）、README 与 `docs/`、release notes v0.2.0–v0.2.3、上游 Issues #36/#45/#48/#49、Thyme-AT 工具与 ADR、本地 agent 工作日志（2026-12-14/16/18）。
- **缺失**：原始 AI 对话记录未归档进仓库（公开侧仅有 `CLAUDE.md`/`AGENTS.md` 指引）；Thyme-Darwin 关闭 Issues、无 PR、无 Discussions；上游作者是否使用 AI 无公开证据；iOS 真机完整游玩验收记录不完整。详见经验总结 §0.2。

## 用法

- 人类读者：按上表顺序阅读。
- Agent / Skill 系统：将 `skills/pvz2-android-port/SKILL.md` 作为移植任务的执行定义挂载；触发词见其 frontmatter。需要逐条对齐用户要求时读 `skills/pvz2-android-port/references/USER-REQUIREMENTS.md`。

## 许可

文档以 MIT 许可（见 [LICENSE](LICENSE)）。背景项目的事实引用已注明出处；其代码与资源许可证不受本仓库影响。游戏资产归 EA / PopCap 所有，本仓库不含任何游戏文件。
