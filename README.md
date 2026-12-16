# PvZ2-mod-Tunnel

安卓《植物大战僵尸 2》改版 → iOS / Windows 移植的**经验沉淀与 Skill 定义**仓库。

本仓库不包含任何移植代码与游戏资源，只沉淀两样可复用资产：

1. **开发经验总结**——对 Thyme-Darwin（及其上游 Reflourished-Darwin）完整开发史、关键决策、技术难点与问题处理方式的结构化复盘，区分事实与推断，并声明资料缺失范围；
2. **移植 Skill 定义**——把上述经验固化为可挂载的 Skill（适用场景 / 核心能力 / 输入要求 / 输出规范 / 能力边界 / 验收清单）。

## 文档

| 文件 | 内容 |
|---|---|
| [docs/DEVELOPMENT-EXPERIENCE.md](docs/DEVELOPMENT-EXPERIENCE.md) | 项目目标与背景、架构/方案演进、关键决策、主要技术难点、问题处理方式、迭代过程、可复用经验与教训、事实/推断对照、缺失范围 |
| [skills/pvz2-android-port/SKILL.md](skills/pvz2-android-port/SKILL.md) | PvZ2 安卓改版移植到 iOS/Windows 的专用 Skill 定义 |

## 背景项目（事实来源）

| 仓库 | 角色 | 许可证 |
|---|---|---|
| [oenderg/Reflourished-Darwin](https://github.com/oenderg/Reflourished-Darwin) | 上游：完成 ELF→Mach-O 静态重链接 + Husk 派生运行时 + 驱动的"最难部分" | GPL-2.0 |
| [BigSmokeGuns/Thyme-Darwin](https://github.com/BigSmokeGuns/Thyme-Darwin) | Thyme 1.0.thy 的 iPhone/iPad/Mac/Windows 移植（本复盘对象） | GPL-2.0 |
| BigSmokeGuns/Thyme-AT（私有） | 地址重定位工具 `tools/relocate/`、ADR、PORT-PLAN、guest-map 报告 | MIT |

## 资料范围声明

- 已核对：Thyme-Darwin 公开提交历史（`thyme-0.1.0` 分支 382 条）、README 与 `docs/`、release notes v0.2.0–v0.2.2、上游 Issues #36/#45/#48/#49、Thyme-AT 工具与 ADR、本地 agent 工作日志（2026-12-14/15）。
- **缺失**：原始 AI 对话记录未归档进仓库（公开侧仅有 `CLAUDE.md`/`AGENTS.md` 指引）；Thyme-Darwin 关闭 Issues、无 PR、无 Discussions；上游作者是否使用 AI 无公开证据；iOS 真机完整游玩验收记录不完整。详见经验总结 §0.2。

## 用法

- 人类读者：按上表顺序阅读。
- Agent / Skill 系统：将 `skills/pvz2-android-port/SKILL.md` 作为移植任务的执行定义挂载；触发词见其 frontmatter。

## 许可

文档以 MIT 许可（见 [LICENSE](LICENSE)）。背景项目的事实引用已注明出处；其代码与资源许可证不受本仓库影响。游戏资产归 EA / PopCap 所有，本仓库不含任何游戏文件。
