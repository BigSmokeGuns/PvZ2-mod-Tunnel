# PvZ2-mod-Tunnel

安卓《植物大战僵尸 2》改版 → iOS / Windows 移植的**经验沉淀与 Skill 定义**仓库。

本仓库不包含任何移植代码与游戏资源，只沉淀三样可复用资产：

1. **开发经验总结**——对 Thyme-Darwin（及其上游 Reflourished-Darwin）完整开发史、关键决策、技术难点与问题处理方式的结构化复盘，区分事实与推断，并声明资料缺失范围；
2. **移植 Skill 定义**——把上述经验固化为可挂载的 Skill（适用场景 / 核心能力 / 输入要求 / 输出规范 / 能力边界 / 验收清单）；
3. **用户要求总表**——Thyme 全过程中用户提出的全部要求（产品形态、命名、设置工具、发布、README 教程、协作方式），含验收标准与换改版复用清单。

## 文档

| 文件 | 内容 |
|---|---|
| [docs/DEVELOPMENT-EXPERIENCE.md](docs/DEVELOPMENT-EXPERIENCE.md) | 项目目标与背景、架构/方案演进、关键决策、主要技术难点、问题处理方式、迭代过程、可复用经验与教训、事实/推断对照、缺失范围 |
| [skills/pvz2-android-port/SKILL.md](skills/pvz2-android-port/SKILL.md) | **可重复执行的移植流水线**（S0 信息收集 → S1 通用文件 → S2 配置 → S3 构建 → S4 文档 → S5 仓库创建 → S6 验收；每阶段有门禁）；末尾附「用户要求基线」压缩版 |
| [skills/pvz2-android-port/references/USER-REQUIREMENTS.md](skills/pvz2-android-port/references/USER-REQUIREMENTS.md) | Thyme 全程用户要求总表 R01–R58：用户要求原意 / 验收标准 / Thyme 落点 + 换改版的可复用验收清单 |
| [skills/pvz2-android-port/GENERIC-FILES.md](skills/pvz2-android-port/GENERIC-FILES.md) | 与具体 mod 无关的通用文件清单（约 75% 的文件），新改版先整体复用 |
| [skills/pvz2-android-port/templates/](skills/pvz2-android-port/templates/) | 模板：`game-json` / `hooks-json`、双语 README、占位符说明、README 渲染脚本、工作流说明 |

## 开工前三问（Skill 强制要求）

使用本 Skill 启动任何移植任务时，**必须先向用户确认**（见 SKILL.md §零）：

1. **mod 原作者是谁**（写入 README 与仓库说明的致谢/作者信息）；
2. **产物是否包含原版 APK 和 OBB**——不包含时，App 首次打开必须引导用户自行导入 APK/OBB；
3. **是否创建 GitHub 仓库**——创建时，README 与仓库描述里要区分版本与各自的作者。

## 背景项目（事实来源）

| 仓库 | 角色 | 许可证 |
|---|---|---|
| [oenderg/Reflourished-Darwin](https://github.com/oenderg/Reflourished-Darwin) | 上游：完成 ELF→Mach-O 静态重链接 + Husk 派生运行时 + 驱动的"最难部分" | GPL-2.0 |
| [BigSmokeGuns/Thyme-Darwin](https://github.com/BigSmokeGuns/Thyme-Darwin) | Thyme 1.0.thy 的 iPhone/iPad/Mac/Windows 移植（本复盘对象） | GPL-2.0 |
| BigSmokeGuns/Thyme-AT（私有） | 地址重定位工具 `tools/relocate/`、ADR、PORT-PLAN、guest-map 报告 | MIT |

## 资料范围声明

- 已核对：Thyme-Darwin 公开提交历史（`thyme-0.1.0` 分支 382 条）、README 与 `docs/`、release notes v0.2.0–v0.2.3、上游 Issues #36/#45/#48/#49、Thyme-AT 工具与 ADR、本地 agent 工作日志（2026-12-14/16/18）。
- **缺失**：原始 AI 对话记录未归档进仓库（公开侧仅有 `CLAUDE.md`/`AGENTS.md` 指引）；Thyme-Darwin 关闭 Issues、无 PR、无 Discussions；上游作者是否使用 AI 无公开证据；iOS 真机完整游玩验收记录不完整。详见经验总结 §0.2。

## 用法

- 人类读者：按上表顺序阅读。
- Agent / Skill 系统：将 `skills/pvz2-android-port/SKILL.md` 作为移植任务的执行定义挂载；触发词见其 frontmatter。需要逐条对齐用户要求时读 `skills/pvz2-android-port/references/USER-REQUIREMENTS.md`。

## 许可

文档以 MIT 许可（见 [LICENSE](LICENSE)）。背景项目的事实引用已注明出处；其代码与资源许可证不受本仓库影响。游戏资产归 EA / PopCap 所有，本仓库不含任何游戏文件。
