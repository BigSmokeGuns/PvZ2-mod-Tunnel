---
name: pvz2-android-port
description: 将《植物大战僵尸2》国际版 Android 改版（数据型、补丁型、混合型）从 APK+OBB 移植到 iOS / Windows，按 S0 五问、S1–S6 构建、调试、验收和统一发布执行。适用于 PvZ2 移植、安卓转 iOS/Windows、ELF→Mach-O 静态重链接、驱动锚点重定位。已验证的后续需求回写使用 pvz2-tunnel-update。
metadata:
  version: '2.1.0'
---

# PvZ2 安卓改版 → iOS / Windows 移植流水线

> 来源：Thyme-Darwin（BigSmokeGuns）+ 上游 Reflourished-Darwin（oenderg）项目经验总结，
> 以及 [Myth-Darwin](https://github.com/BigSmokeGuns/Myth-Darwin/) 混合型移植实践；
> Windows 功能形态以 [PvZ2LegendEX-Darwin](https://github.com/BigSmokeGuns/PvZ2LegendEX-Darwin) 为基准。
> 方法论详见仓库根目录 `docs/DEVELOPMENT-EXPERIENCE.md`。
> **用户全程要求**已单独成表：`references/USER-REQUIREMENTS.md`（R01–R69，含验收标准、Thyme 落点与换改版复用清单）；文末「七、用户要求基线」是它的压缩版。

本 Skill 把移植过程固化为**可重复执行的流水线**。它分两条轨道：

- **轨道 A（通用文件）**：与具体改版无关、可直接复用的一整套基础设施（`converter/` 转换器、
  `runtime/` 运行时与宿主、`scripts/` 构建/发布/校验脚本、`docs/` 架构文档、`build.sh`、
  工作流模板）。这些在仓库里维护一份，新改版直接取用。
- **轨道 B（改版配置）**：每个改版独有的少量参数（改版名/作者、包名/OBB 名/版本、
  各库 SHA-256、地址锚点、README 与发布说明）。它们全部由数据文件驱动，
  **不写死在通用代码里**。

---

## 零、开工前五问（S0 强制门禁，R59–R61）

首次启动新改版移植任务，必须按下列顺序逐条询问用户，等待每题回答并记录；推荐默认值由用户明确接受。Q5 的条件追问也必须回答。五问全部完成前只收集用户提供的信息，不创建仓库、不修改文件、不执行分析或构建。后续同一改版的修复和更新复用已确认答案，用户改变选择时更新记录。

1. **Q1 改版原作者或团队是谁？** 同时记录改版显示名、署名顺序、移植作者（账户/团队）。默认以用户确认的署名为准；信息不足时记录「待确认」，由用户确认该状态。README、About 和发布说明区分原作者与移植作者。
2. **Q2 改版群组链接是什么？** 请求官方 Discord 邀请或 QQ 群号/入口，用于双语 README 安装第一步。默认采用可核实的官方群组；若没有或无法核实，使用作者 Bilibili 主页或官方公告；也无法确定时注明「待确认，请以作者官方公告为准」，不得捏造链接。
3. **Q3 需要移植到哪些平台？** iOS / Windows / 两者，默认两者（iOS 优先）。记录最低系统及优先级。选单平台允许只开发和测试该平台；正式发布仍须同时完成 Windows zip 和 iOS ipa 的同版本构建及验收。
4. **Q4 仓库头图文件在哪里？** 默认「无」，有图时记录用户提供的路径并确认文件存在，双语 README 使用同一头图。头图与应用图标分别管理。
5. **Q5 项目是否已创建 GitHub 仓库？** 已有则询问仓库链接，确认归属与目标分支；没有则继续问「创建 / 不创建」（默认不创建直至用户确认），选创建再问「私有 / 公共」（默认私有，用户确认后创建）。不创建则交付本地配置、文档与构建入口，不做远程发布。

S0 答案驱动 S1–S6。正式分发统一采用 Slim，玩家自带合法 APK+OBB；Full 仅在用户明确要求自用构建且具备相应权限时考虑（R03/R04/R32/R60）。APK/OBB 不入 Git，公开下载附件始终采用 Slim。原三问中的 Full/Slim 问题由这一默认规则取代，无须成为第六个必答问题。

---

## 一、适用场景

**适用（满足全部）：**

1. 目标是《植物大战僵尸 2》**国际版**的安卓改版（APK + OBB 形态），改版属于**数据型、补丁型或二者混合**：
   - 数据型：只改 OBB 内 RSB/RTON/PTX/PAK 等资源；
   - 补丁型：直接修改游戏库（如 `libPVZ2.so`）；
   - 混合型：既有直改的库，又有独立钩子库（如 `libPVZ2EVO.so` / `libTonyProject.so`）运行时 hook。
2. 目标平台为 **iOS（15.5+，免越狱、免 JIT）** 和/或 **Windows（x64，免模拟器）**；macOS 可作为明确要求的额外本地目标，正式 Release 固定双平台。
3. 接受"不碰引擎"：不重写游戏逻辑、不做资源格式转码（RSB/RTON/PTX 保持安卓原样）。
4. 拥有改版的**合法自用副本**（APK + OBB），并接受游戏文件不入库、不分发。

**不适用（任一命中即停）：**

- 目标是重制/重写引擎、跨平台联机、内购、安卓↔iOS 存档迁移；
- 目标是官方正版移植或任何含分发 EA 原始资源的交付；
- 改版更换了引擎世代导致 OBB/RTON schema 与基座不兼容（先做 schema 适配评估，不在本 Skill 范围）；
- 期望"一次移植、永久有效"——换基座版本或换改版都要重做地址重定位（见能力边界）。

**额外信息收集（S0 细化，在五问全部确认之后补充）：**

- 改版包名、`versionName`、基座版本（取证：`libPVZ2.so` 内 `Draper client version set to: <ver>`）
- 改版形态（补丁型 / 钩子型 / 混合型）、有无 CDN
- 目标平台优先级（iOS / Windows）与最低系统版本
- 仓库归属与可见性（公开 / 私有）、仓库名（`<Mod>-Darwin` 风格）

---

## 二、可重复执行流水线（S0–S6）

每个阶段都有**门禁（gate）**：没过门禁不进入下一阶段。

### S0 信息收集与决策锁定

- [ ] 逐条完成**零节五问**及 Q5 条件追问，记录答案、来源、默认值确认及待确认项。
- [ ] 采集改版标识：包名、`versionName`、`versionCode`、OBB 名、基座版本、模组形态、有无 CDN。
- [ ] 计算 APK / OBB 的 SHA-256 与体积；列出 `lib/arm64-v8a/*.so` 清单与哈希。
- [ ] 确认 Q3 平台及优先级；正式交付采用 Slim，记录用户明确要求的自用 Full 例外。
- **门禁**：五问与条件追问均已书面确认，改版标识四元组（包名/版本/OBB 名/基座版本）、输入哈希、平台及交付形态已确定。允许头图为无、社区/署名待确认（须经用户确认），技术必要项缺失则取证或报告阻塞。

### S1 通用文件准备（与具体 mod 无关，可直接复用）

通用资产分两批，**先备齐再动配置**：

1. **本仓库 `skills/pvz2-android-port/` 提供的模板与清单**（见下）：
   - `GENERIC-FILES.md`：与具体 mod 无关的通用文件清单（约 75% 的文件），新改版先整体拷入；
   - `templates/game-json.template.json`：游戏描述 schema（OBB 名、APK/OBB/各库哈希与体积、`mod_lib`、`cdn_url`、`inputs`）；
   - `templates/hooks-json.template.json`：钩子表（补丁型为空数组）；
   - `templates/README.template.md` / `templates/README.zh-CN.template.md`：带占位符的 README 骨架；
   - `templates/render-readme.py`：用 S0 的答案一键渲染两份 README（占位符见 `templates/PLACEHOLDERS.md`）；
   - `templates/WORKFLOW.md`：GitHub 工作流与发布的骨架说明。
2. **移植工程自带的通用基底**（来自 Thyme-Darwin / Reflourished-Darwin 系工程，逐文件拷贝不改动）：
   - `converter/`：`aot-convert.py`（ELF→Mach-O 静态重链接）、`aotlib.py`、`aot-hooks.py`、
     `aot-hook-sites.py`、`bionic-shim.c`、`build-shim.sh`、`check-build.py` 等；
   - `runtime/`：`converter/bionic-shim.c` 之外的运行时内核（`runtime/src/translation-layer-next/`）、
     宿主 `pvz2-ios.m` / `pvz2-macos.m` / `pvz2-windows.c` 等；
   - `scripts/`：`gen-game-header.py`（从 JSON 生成 `pvz2-game.h`，**参数化入口**）、
     `app-version.sh`、`check-repo.sh`、`fetch-inputs.py`、`app-icon.sh`、`make-dmg.sh`、
     `package-release.sh`、`update-*-appcast.py` 等；
   - `docs/`：`ARCHITECTURE.md` 等架构说明；
   - 根文件：`build.sh`、`LICENSE`（取决于上游许可证，GPL-2.0 场景必须为 GPL-2.0）、
     `.gitignore`、`.github/workflows/`（`check.yml` 等）；
   - `runtime/tools/pvz2-game.h` 由 `scripts/gen-game-header.py` 生成，**不要手改**。

**判定标准**：一个文件如果**不含任何改版名/包名/哈希**，它就是通用文件，直接复用；
含改版名的用「改为占位符 + 用数据生成」的方式参数化，绝不手写死。

**门禁**：通用基底已就位，且没有残留上一个改版的名字（`grep -ri <旧改版名>` 为空；除非是真实技术注释）。

### S2 改版配置（把 S0 的答案写进数据，而不是写进代码）

- [ ] `data/game-<version>.json`：按 S0 的四元组与哈希填好（参考 `templates/game-json.template.json`）。
- [ ] `data/hooks-<version>.json`：补丁型 `{"hooks": []}`；钩子型/混合型按实际钩子机制验证是否需录制、烘焙及库加载配置。
- [ ] 跑 `scripts/gen-game-header.py` 重新生成 `runtime/tools/pvz2-game.h`（包名/OBB 名/标题/哈希的同源出口）。
- [ ] 若仓库含旧改版名残留：用 `grep -ri` 全仓扫描并逐个参数化（包括窗口类名、注册表键、
      AppUserModelID、Discord/更新 URL），**注意"玩家看不见但机器看得见"的雷**（包名、OBB 目录、通配符）。
- **门禁**：`scripts/check-repo.sh` 通过；`grep` 无旧改版名残留；`gen-game-header.py --check` 一致。

### S3 构建与调试（按 F0–F6 阶段，同原口径）

详细阶段与门禁见「三、核心能力」与「六、验收清单」。
关键产物：

- `build.sh` 负责转换与打包；`--slim` 时不含 APK/OBB（正式分发统一 Slim）。
- 构建优先走 GitHub Actions：macOS runner 出 iOS/Mac；交叉出 Windows。Q5 已授权创建或连接仓库时，若 CI 依赖远程仓库或构建输入，可在 S3 先执行 S5 中必要的仓库接入、推送和 draft 输入准备，S5 复核结果；Q5 不创建时使用实际可用的本地工具链，缺少工具链则交付可运行配置并记录构建待完成。先按 Q3 优先级验证，队列或构建失败执行本节的重试协议。
- 调试顺序按「排障速查」表；崩溃拿 `.ips` 前不需要乱改。

**门禁**：目标平台分别证实启动、导入与实际关卡体验；单平台开发只验收其目标，正式发布前必须通过双平台验收。

#### S3.1 混合型优先按 Myth 路线处理（R62）

用户指定技术方法时，优先使用该方法并以证据验证可行性。对于仅有 APK+OBB 的数据型、补丁型及混合型改版，默认视为可尝试移植；原始源码和现成地址库均不是前置条件。iOS 的核心路线为 ELF→Mach-O AOT 静态重链接 + 驱动锚点重定位，Windows x64 沿用宿主和首启重编译，资源原样投递。

1. 从用户提供的 APK 提取 ARM64 游戏库和全部原生模组库，通过 ELF 依赖、JNI 导出、初始化入口及 OBB 资源取证，核实是否依赖外部 CDN。
2. 先查 [Myth-Darwin 的驱动地址报告](https://github.com/BigSmokeGuns/Myth-Darwin/blob/main/docs/reports/f1-guest-map.md) 和 [原生钩子报告](https://github.com/BigSmokeGuns/Myth-Darwin/blob/main/docs/reports/f2-native-hooks.md)。选同世代参照库，使用 .eh_frame 函数边界、字符串种子、调用图、邻域签名、RTTI/vtable、全局引用与指令流匹配恢复目标锚点。参照库只作分析，用目标调用点验证板级偏移与白名单。
3. 逐个转换和适配目标原生库，核对加载器候选、依赖、初始化顺序、JNI、FORTIFY、桩和钩子机制。只有实证需要时生成烘焙表；所有修改可 diff、可重跑，不重写游戏源码。
4. 输出带 ref/guest 值、证据、置信度的锚点报告，复核低/中置信项；用加载日志、真实启动和关卡输入验证。目标库不兼容、关键资源缺失或无可验证锚点时记录阻塞证据和待确认项，不能宣称已完成。

Myth 已证明混合型路线无需原始源码或现成地址库即可开展并取得 Windows 可运行成果。仍需验证每个目标的架构、依赖与平台兼容性。

#### S3.2 GitHub Actions 重试协议（R63，固定顺序）

以同一目标提交、同一工作流的构建任务为计数单位。每次提交指 dispatch 或重跑对应工作流；保留 run URL / attempt。只在明确终态后计数，禁止重复并发派发同一任务；用户停止指令立即执行。明确代码错误先取证修复后再触发验证，修复不抹去本轮已发生的失败记录。

| 阶段 | 必须执行 |
|---|---|
| 第一轮 | 首次运行及重试，连续失败累计 5 次时暂停，询问用户是否等待 10 分钟后继续；用户同意才等待满 10 分钟。 |
| 第二轮 | 等待结束后再次派发，连续失败 5 次时等待满 30 分钟。 |
| 第三轮 | 等待结束后再次派发，仍连续失败 5 次则停止提交并向用户报告。 |
| 挂机 | 用户明确要求挂机后，按每轮最多 5 次、每次失败后间隔 10 分钟执行；持续至成功或用户停止。循环默认无上限，每轮报告轮次、时间及结果。已有运行先观察终态。 |

失败包括 workflow 明确 failure/报错，以及 cancelled 且无失败步骤（按基础设施排队计数）；queued/in_progress 尚未结束时等待，不重复派发。成功则结束当前连续失败序列，并验证下一阶段或另一平台。若用户拒绝等待，停止派发并报告。每次记下工作流名称、平台、提交 SHA、run/attempt、UTC 或当地时间、结论、错误步骤、日志尾部（基础设施取消无日志时注明）和链接。最终报告全部失败记录及成功产物（如有）。

#### S3.3 Windows 植物指针与十字高亮适配（R69）

- Windows 的「游戏」设置必须提供「指针显示选中植物」与「十字标记亮度」，默认启用指针预览、亮度 45%，亮度范围 0–100%，通过共用 `settings.ini` 持久化并在游戏中生效。
- 玩家通过快捷键或鼠标单击植物卡槽选中植物后，将指针移入草坪，必须在指针位置显示正确的植物预览，同时按亮度设置高亮其所在行和列。遵循游戏原生放置判定：非法种植格、草坪外、未选中或取消选中时隐藏相应十字；不得以固定网格或无条件高亮掩盖错误。
- F1 取证覆盖驱动中所有光标相关硬编码地址，即使没有 `GUEST_` 前缀：LawnApp 全局/GOT 与 Board getter、草坪几何字段、放置服务全局与初始化函数、分配器入口、原生放置判定以及光标类 vtable、网格检查函数。用目标库调用点、ELF 重定位、RTTI 和归一化指令流逐项确认；目标构建变化时重新验证，不能直接照搬另一个改版的数值。
- 按正确层次排查：选中状态和植物资源 → `grid_valid`（应用与草坪几何）→ `placement_known`/`placement_allowed`（目标原生判定）→ Windows 十字绘制与亮度。可用 `TL_PVZ2_CURSOR_STATS=1` 和 `TL_PVZ2_CURSOR_VALIDITY=1` 取证；合法格应有 `valid 1`、`known 1 allowed 1`、`cross 1`，需要结合实际关卡观察截图和日志。
- 若已有游戏正常运行，优先针对证据修复，不必整项目重建。若确实无法可靠修复，按用户要求采用独立新工程与新分支重新移植，再通过同一验收。任何有修复的项目按 R64 统一升版、重建 Windows 与 iOS 并发布新版；已经正常的项目无需为这项修复升版。


### S4 文档生成（README / 仓库描述 / 发布说明）

由 S0 的答案**自动生成**，不要手写后再忘改：

1. **README（双语）**：必须区分并写明——
   - **mod 原作者**（来自 Q1）；
   - **移植作者 / 移植仓库**（本人）；
   - **本次移植的版本**、**游戏版本**、**支持的平台**；
   - 正式 Slim 版导入说明，所需 APK/OBB 文件名、体积、游戏版本及实际校验要求；
   - 官方社区渠道或已核实替代渠道（Q2），Windows 与 iPhone/iPad 分步安装、默认按键及存档位置；
   - 仓库头图（Q4）、仓库链接（Q5）、真实运行状态与待验证项。
   模板见 `templates/README.template.md` / `README.zh-CN.template.md`，
   用 `templates/render-readme.py <answers.json> <out-dir>` 一键渲染（占位符说明见 `templates/PLACEHOLDERS.md`）。占位符：
   `{{MOD_NAME}}`、`{{MOD_AUTHOR}}`、`{{HOST_AUTHOR}}`、`{{GAME_VERSION}}`、`{{APP_VERSION}}`、
   `{{PLATFORMS}}`、`{{INCLUDE_GAME_FILES}}`、`{{REPO_URL}}`、`{{LICENSE}}`、`{{BANNER}}`、`{{COMMUNITY_EN}}` / `{{COMMUNITY_ZH}}`、`{{STATUS_EN}}` / `{{STATUS_ZH}}`。
   新增大写占位符直接传入 answers.json；安装步骤继续使用现有双语字段，详见 `templates/PLACEHOLDERS.md`。
2. **仓库描述（About）**：一句话，注明改版名/版本、实际平台及 `Original mod: <原作者>; Port: <移植作者>`。
3. **release-notes/<version>.md**（双语）：更新点 / 用法 / 下载表 / 日志位置 / 反馈渠道。
4. **`data/game-*.json` 之外的"游戏描述"字段**：`notes` 数组里写清原作者与来源，便于自动生成
   不用重复采集。

**门禁**：中英 README 同步、顶部互链，署名、渠道、头图（有则显示）、目标平台、版本、Slim 导入及两平台安装步骤、真实状态一致。尚未交付的平台明确标注待完成。

### S5 仓库接入与创建（Q5）

- [ ] 已有仓库：确认 URL、归属、分支和当前配置，再接入；创建仓库：按确认的可见性执行 `gh repo create <owner>/<Mod>-Darwin --private` 或 `--public`，设置 About 描述；选不创建则仅本地交付。
- [ ] 核对现有 remote 与分支；没有 remote 才按需添加。获得用户本次推送授权后推送到指定分支。
- [ ] 用户授权将构建输入上传至指定仓库后，建名为 **`build-inputs`** 的 **draft release**，上传 APK + OBB 两个资产
      （资产名必须与 `data/game-*.json` 的 `inputs` 一致；**GitHub 会丢弃非 ASCII 资产名字符，
      建议用纯 ASCII 名，例如 `1.0_<slug>.apk`**）。
- [ ] 按 Q3 触发已核实的主工作流；Windows 依赖 ANGLE 构建资产时先准备对应 ANGLE 工作流产物。
- [ ] 构建产物先汇集到同一版本 draft，S6 完成后才发布；具体工作流文件名按目标仓库核实。

**门禁**：目标平台 Actions 验证通过；若采用 `build-inputs`，两项资产名称均与 JSON 配置一致；本地分支完成相应本地验证。

#### 统一 Release 发布规范（R64–R65）

- 每次任一平台功能或修复完成，递增统一的移植版本 VERSION，使用同一源码提交及同一版本重新构建 Windows x64 Slim zip 和 iOS Slim ipa。即便另一平台代码没有变化也必须重建并升版。
- 唯一正式 tag 为 v<版本>；先到者进入对应 draft，两个正式附件齐全并通过 S6（含实际运行）才对外发布。保留失败或待验证草稿，向用户报告其状态。
- 每个新正式 Release 恰好两个上传附件，Windows zip 和 iOS ipa。GitHub 自动生成的 source code 不计入；build-inputs 草稿属于 CI 输入，另行管理。macOS 额外本地构建不得混进本正式 Release。
- 废弃 Windows/iOS 各自独立版本、windows-v*/ios-v* 分平台发布、沿用旧包或仅补发一个平台的旧策略。历史发布记录保留真实状态。
- 示例：Windows 从 0.1.0 升至 0.2.0，即使 iOS 无代码变化，也重新构建 0.2.0 IPA，与 0.2.0 Windows zip 一起发 v0.2.0。
- 发布页中英更新说明含真实附件下载表（两行文件名、实际字节数或可读大小、链接），校验 zip/ipa 内版本、VERSION、tag、下载表与相同提交。发布前确认附件两个、可下载、可安装，发布后核对实际页面。

### S6 验收

见「六、验收清单」A–E 五段。**A 段（合规）先过，不过不发布。**

---

## 三、核心能力（沿用原能力矩阵）

| 能力 | 内容 | 阶段 |
|---|---|---|
| **游戏描述参数化** | 以单一 `data/game-<版本>.json` 为唯一事实源（OBB 名、各 `.so`/APK/OBB 的 SHA-256、`mod_lib`、`cdn_url`）；`gen-game-header.py` 生成 `pvz2-game.h` | S2 / F0 |
| **ELF→Mach-O 静态重链接** | 构建期把 APK 内 ARM64 `.so` 转成普通 Mach-O dylib：代码保原偏移、数据迁独立段、重定位交由链接器生成 rebase/bind、Darwin 禁用寄存器/指令打桩；输出符号映射与构建自检 | S3 / F0 |
| **驱动地址重定位** | 对无 `.symtab` 的库做函数级二进制对比恢复锚点：`.eh_frame` 边界 → 字符串种子/调用图投票/邻域签名传播 → RTTI 命中 vtable → 读者投票定位全局 → 抹 PC 立即数后比对指令流量化置信度 | S3 / F1 |
| **运行时适配** | 无 Java VM 的 JNI（含 `instance→getClassLoader→loadClass` 三连）、bionic libc 差异（含 FORTIFY）、EGL/GLES over ANGLE、OpenSL ES 音频、安卓式启动顺序与生命周期映射、AOT 库发现（MYTH 的 EVO/TonyProject 必须加入 AOT loader 候选） | S3 / F2 |
| **双平台宿主** | iOS（UIKit、触摸/硬件键盘、文件导入、崩溃交还系统）、Windows（窗口/键鼠、设置工具、超采样与抗锯齿呈现、x64 首启重编译） | S3 / F3,F4 |
| **分层测试与取证** | CI 冒烟三态 → 像素比对 → 设备人工清单 → 发布前真机截图；崩溃日志分段与 `.ips` 取证 | F2–F5 |
| **合规与发布工程** | 游戏文件不入库门禁、草稿 release 喂 CI、slim 产物 + SHA-256 导入校验、一个版本一条 release、版本自洽校验 | S5 / F3–F6 |
| **文档与仓库生成** | README 双语模板 + 占位符替换；仓库 About 描述区分作者与版本；release notes 自动组织 | S4 |
| **知识沉淀** | 崩溃/陷阱按"停在哪 / 根因 / 通用教训"入表；方法论→提示词→Skill 三层文档可持续追加 | 全程 |

---

## 四、输入要求

### 4.1 必需输入

| 输入 | 规格 | 用途 |
|---|---|---|
| 改版 APK | `lib/arm64-v8a/*.so` 可读；记录整体 SHA-256 | 提取游戏库做转换与地址重定位 |
| 改版 OBB | PopCap RSB v4 容器（魔数 `1bsr`）；记录 SHA-256 与体积 | 资源原样投递（不做转码） |
| 基座版本号 | 取证自库内字符串（如 `Draper client version set to: 10.0.1`） | 判定与参照库的世代距离 |
| 改版标识 | 包名（如 `com.ea.game.pvz2_myt`）、OBB 文件名、显示名 | 宿主/脚本/目录路径全局一致 |
| 参照 `.so` | **同世代**官方或另一改版的 `libPVZ2.so`（仅作分析，不入库） | F1 函数级匹配的对照系 |
| **五问答案**（S0） | 原作者 / 官方社区 / 平台 / 头图 / 仓库及条件追问 | 决定整个流水线的分支路径 |

### 4.2 环境要求

- 构建：GitHub Actions 的 macOS runner（iOS/IPA）+ Linux runner（llvm-mingw 交叉出 Windows）。
  开发机可以没有 Xcode/MSVC——本地只做静态分析、Python 工具与代码修改。
- 工具链：地址重定位工具集、转换器、构建自检脚本、仓库清洁门禁脚本。
- 凭据：仅 CI 自身 token 读取草稿 release；**游戏文件绝不进 git**。
- 通用文件清单（S1）已备齐；每个改版只需新增 `data/game-<版本>.json`、`.github/workflows/` 里少量命名。

### 4.3 输出规范（产物命名沿用旧版）

| 产物 | 形态 | 命名 |
|---|---|---|
| iOS | 免越狱可签 `.ipa`（正式发布 Slim 壳：不含 APK/OBB，应用内引导导入 + SHA-256 校验；Full 版仅供自用） | `PvZ2-<改版名>-<app版本>-iOS.ipa` |
| Windows | 便携 zip（游戏文件放同级 `Game/` 或 Settings 导入）；x64 可玩（首启重编译属正常耗时） | `PvZ2-<改版名>-<app版本>-Windows-x64.zip` |
| macOS（明确要求的额外本地构建） | `.dmg` | `...-macOS.dmg` |
| 发布载体 | 一个 app 版本一条 GitHub Release，恰好两个正式 Slim 附件同 tag；先到建 draft，齐全且通过 S6 才发布 | tag `v<app版本>` |

---

## 五、能力边界

**做：**

- 安卓改版的 ARM64 游戏库 → iOS/Mach-O（及 Windows 运行形态）的**静态**转换与运行时适配；
- 驱动锚点/结构体偏移/vtable 的**重定位**与证据化验证；
- 启动链路、渲染呈现、输入映射、生命周期、崩溃取证的排障与修复；
- 双平台构建流水线、冒烟测试、发布与版本自洽校验；
- 合规门禁（不入库资源、许可证纪律）；
- 由用户答案驱动的 README / 仓库描述 / 发布说明生成与仓库创建。

**不做：**

- 引擎重写/重制、玩法逻辑修改；
- RSB/RTON/PTX/PAK **格式转码**（资源保持安卓原样）；
- 运行时 JIT/翻译注入（iOS 禁止；Windows 仅允许既定的首启一次性重编译）；
- dylib 注入式补丁（只允许可 diff 的静态脚本改动）；
- 安卓↔iOS 存档迁移、联机、内购、广告/追踪 SDK 接通（一律 0 值/空实现）；
- 分发任何含 EA 原始资源的包体、提供破解/盗版下载链接；
- 引入 AGPL 代码（可参考其公开格式文档，实现自行编写）。

**边界条件与降级策略：**

| 条件 | 行为 |
|---|---|
| 拿不到同世代参照 `.so` | 只能纯反汇编定位，工作量翻倍；必须书面升级风险并要求更多人工确认 |
| 换基座版本或换改版 | 全部 GUEST 锚点、偏移、vtable 白名单作废，**重做 F1**；JNI 若两侧按名导出则契约可保留 |
| 钩子型模组 | 根据目标 mod 的实际钩子机制进行库发现、依赖及钩子验证；有需要才录制和烘焙，缺失阻断级钩子证据时停止验收 |
| 有 CDN 的改版 | 保留 CDN 路径与缓存回退逻辑；无 CDN 必须改 OBB 本地投递 |
| 本机无 Mac/MSVC | 优先使用经授权的 CI；无可用 CI 时交付本地配置并报告缺少的平台工具链 |
| CI `cancelled` 无失败步骤 | 视为 infra 排队超时，计入 S3 重试失败次数 |

**许可证边界**：若上游为 GPL-2.0（如 Reflourished-Darwin），派生仓库与分发产物必须 GPL-2.0 并附源码。
本 Skill 定义本身可独立分发，但实施项目须自查许可证传染。

---

## 六、验收清单

### A. 资料与合规（先过，不过不发布）

- [ ] **五问答案已记录**：署名、社区、平台、头图和仓库处理一致；正式包统一 Slim。
- [ ] `data/game-<版本>.json` 与实际 APK/OBB 的 SHA-256 全部一致；钩子表与模组形态匹配（补丁型必为空）。
- [ ] 仓库清洁门禁通过：无 `apk/obb/ipa/pak/ptx/rton/pam/so/dylib` 等解包产物，文档无游戏文件直链。
- [ ] 游戏输入只存在于草稿 release 或本地 `Game/`，CI 读后即弃。
- [ ] 许可证正确（派生 GPL-2.0 则仓库与产物声明一致、附源码）；无 AGPL 代码引入。
- [ ] 所有 Mach-O/PE 改动均为可 diff 脚本产物，无注入式补丁；工具链重跑幂等。

### B. 地址与启动（F1/F2 门禁）

- [ ] 地址恢复报告覆盖全部锚点，每行有证据与置信度；低置信项有人工复核记录。
- [ ] vtable/偏移类锚点已按目标构建核实（同名 vtable 可能撞表，须 RTTI 名区分；板级偏移须按调用点反推）。
- [ ] Windows 端能启动到主界面；能进教程关、种植、收阳光、过关。
- [ ] 启动崩溃四连已排查：初始化顺序（`init(cxx)→init(nimble)→onload(nimble)→init(game)→onload(game)`）、
      签名表覆盖全部新增函数、JNI 三连完整、噪音项（联机/广告/HTTP）已 0 值化。
- [ ] "未解析导入 / 阻断级 UNIMPLEMENTED"计数为 0。
- [ ] **AOT 库发现**覆盖本改版全部已转换库（混合型模组的额外钩子库已加入 AOT loader 候选列表，日志出现
      `N converted libraries` 且 N 等于转换库个数）。

### C. 产物与运行（F3/F4 门禁）

- [ ] Windows：x64 首启重编译完成且二次启动即进；连续运行 30 分钟无崩溃；声音正常；存档可写；
      OBB 路径按包名正确解析。
- [ ] Windows：窗口可固定/可缩放；画面无拉伸糊化；抗锯齿生效；**无"有声音能交互但全黑"**；
      快捷键全部可用（含种子槽/铲子/暂停）。
- [ ] iOS：签名安装成功；真机启动进关；切后台再回来状态正确；30 分钟稳定；
      崩溃时系统能产出 `.ips`（崩溃路径交还系统而非 `_exit`）。
- [ ] **正式 Slim 版**：产物内无任何 APK/OBB；无游戏文件时引导导入流程可用，
      SHA-256 不匹配的文件被拒绝；导入后即玩。
- [ ] 图标/显示名/包名/OBB 名全一致；标题栏、任务栏、快捷方式均为改版图标。

### C.1 Windows Settings 强制验收（R66，LegendEX 功能形态）

- [ ] Windows zip 必须含可独立启动的 `PvZ2 <改版名> Settings.exe`，与游戏共享 settings.ini，中文界面、DPI/图标正确。
- [ ] 五页同级且顺序为常规、游戏、键盘、文件、关于。常规支持分辨率/窗口、画质/抗锯齿；游戏支持关卡显示按键、种植方式；键盘支持种子包、铲子、暂停、全屏等实际游戏快捷键的修改、冲突检测、清除和默认恢复（暂停默认 Esc）。
- [ ] 文件页覆盖显示/打开存档目录，导入和导出 pp.dat、覆盖确认默认否并警告丢失，导入任意文件名的 APK/OBB 后复制到 Game/ 标准路径、显示导入状态、打开 Game/ 和游戏数据/日志目录。关于页显示版本与更新信息（有配置时）。
- [ ] 实际启动独立设置工具，验证每页操作及设置与游戏联动，导入后游戏可启动、错误文件拒绝或给出错误提示，存档导出/导入和取消覆盖均有证据；实测关卡内快捷键。仅有 UI 或 CI 绿灯不足以通过。

### C.2 Windows 指针预览与十字标记强制验收（R69）

- [ ] 「游戏」页有「指针显示选中植物」与「十字标记亮度」，默认启用、45%；实测关闭/开启、亮度 0、45、100 及保存后重启恢复，设置与实际画面一致。
- [ ] 实际进入目标改版关卡，分别用快捷键和单击植物卡槽选中植物；指针移到合法草坪格时，显示正确植物及对应行列十字，移动格子时同步更新。非法格、草坪外、取消选中时十字正确隐藏。
- [ ] 至少分别记录快捷键及鼠标路径的截图与日志，合法格 `valid 1`、`known 1 allowed 1`、`cross 1`；不能仅凭设置工具存在、原生半透明植物或 CI 标题界面冒烟通过验收。
- [ ] 目标游戏的相关地址已在 F1 报告逐一确认，宽高比例变化时复测行列对齐；任一改版修复后执行 R64 双平台统一发布。

### D. 内容与性能（F5/F6 门禁）

- [ ] 逐世界抽查关卡 + 时空风暴首关 + 随机支线关：无缺图块、无静音、无默认动画、无"未知 ID"回退。
- [ ] 改版特有内容（植物/僵尸/关卡）全部可达。
- [ ] 关键关卡帧率 ≥ 同设备官方同基座的 90%。
- [ ] 发布前**真机截图人工比对**通过（CI 全绿不算数）。
- [ ] 仅新建档可玩（不做存档迁移），存档目录在约定的数据文件夹内。

### E. 发布（出门条件）

- [ ] 同一 tag 恰好两个正式附件（Windows zip + iOS ipa，GitHub 自动生成的 source code 除外）；双平台均为新版本重新构建，draft 合并和验收门禁正常。
- [ ] 文件名以平台结尾；Windows 包内版本、IPA 内版本、仓库 VERSION、tag、下载表一致，核实两个附件实际文件名与大小。
- [ ] README/仓库描述**区分了 mod 原作者与移植作者**、写明了版本与平台（Q1/Q3/Q5）。
- [ ] Release notes 双语完整（更新点/用法/下载表/日志位置/反馈渠道）。
- [ ] 安装文档覆盖签名方式与首次启动导入步骤；README 的 Status 反映真实状态。

---

## 七、用户要求基线（Thyme 全程要求，换改版时逐条对齐）

> 完整版：`references/USER-REQUIREMENTS.md`（R01–R69：用户原意 / 验收标准 / Thyme 落点 + 逐条验收清单）。
> 这里是压缩版；执行任何移植任务前先按这 8 组对齐，不要在用户没要求的地方自作主张，也不要漏掉用户已经明确要过的东西。

### A. 路线与边界
- 平台：iOS（优先）+ Windows x64 可玩；免越狱、免 JIT、免模拟器（R01）。
- 不碰引擎、不转码资源（R02）。
- 公开仓库/文档不得含游戏解包文件或游戏直链；产物默认 slim，玩家自带 APK/OBB（R03/R04）。
- 许可证随上游（GPL-2.0 + 源码）；补丁静态可 diff；工具幂等；构建优先走 CI，保留可用的本地工具链路径（R05–R08/R61）。

### B. 命名 / 品牌 / 图标
- 改名规则：`Reflourished`→`Thyme`（有空格留空格、无空格不加），`rfl`→`thy`（R10）。
  显示名 `PvZ2 Thyme`、类名 `PvZ2Thyme`、文件 `PvZ2-Thyme-…`、包名/OBB 名用改版本体名。
- 保留描述上游真实库的注释（R11）。
- 图标用改版图标，覆盖 exe、设置程序、标题栏、任务栏、发布页（R12）。
- 「回退到 0.1.0」= 名字/图标/功能范围回退，不是丢弃已做完的启动适配（R13）。

### C. Windows 体验
- 窗口大小可锁不拉伸；抗锯齿强度可调且立即生效（R15/R16）。
- 快捷键全部可用、可自定义、关卡内标按键（R17）；全黑是阻断 bug（纹理未分配存储，R18）。
- 快捷键和鼠标选卡后，草坪上同时显示正确植物预览及对应行列十字，亮度可调且默认 45%；原生放置判定及实际关卡双路径验收（R69）。
- 软件、README、发布页全中文；移除 Discord（R19/R20）；存档在 `data\`，更新不丢（R21）。

### D. Windows 设置程序 `PvZ2 Thyme Settings.exe`
- 独立可运行；5 页同级：常规 / 游戏 / 键盘 / **文件** / 关于（R24/R25）。
- 文件 → 存档：显示并打开 `<saves>\sdcard\Android\data\<pkg>\files\No_Backup`；导入 `pp.dat`（已有则弹窗确认覆盖，**明确警告可能丢失原存档，默认否**）；导出 `pp.dat`（R26）。
- 文件 → 导入游戏文件：任选文件名（APK / OBB），**程序默默改名**为 `pvz2.apk` 与 `main.713.<pkg>.obb` 放进程序旁 `Game/`，页面显示是否已导入（R27）。
- 文件 → 游戏数据与日志（`pvz2.log`）入口保留（R28）；设置项与游戏共用 `settings.ini`（R29）。

### E. iOS 形态
- `.ipa` 是**纯壳**：先装 ipa，首启用系统文件选择器依次导入用户自己的 APK → OBB 才能玩；SHA-256 严格校验，错文件拒绝（R32/R33）。
- 也支持文件 App/Finder 手动放 `Documents/pvz2.apk` + `Documents/obb/main.713.<pkg>.obb`（R34）。
- 崩溃日志带库名+偏移+栈帧；崩溃交还系统产出 `.ips`，不许 `_exit`（R35）。

### F. 发布
- 一个版本一条 release：zip + ipa 同 tag，任一平台更新都须重建两平台并一同发布（R37/R38/R64）。
- `VERSION` == ipa 版本 == tag；文件名以平台结尾含版本（R38/R39）。
- 发布页中文（更新点 / 全部改动 / 下载表 / 安装 / 日志路径 / 反馈）（R40）。
- **每次功能或修复完成 = 更新 GitHub 页面 + 发布版**（R41）；发布前除 CI 外要有真实截图人工确认（R42）。

### G. 文档
- 中英 README 同步、顶部互链（R45）。
- **必须有「安装游戏」教程**：第一步写明「去官方 QQ 群或者 Discord 下载游戏文件」，再给 Windows 与 iPhone/iPad 的安装步骤、文件名/版本要求、按键、存档位置（R46）。
- 不可核实的信息不编造（QQ 群号查不到就指向作者 B 站主页/官方公告）；README Status 反映真实状态（R47/R48）。

### H. 协作
- 报 bug 先找根因证据链再修；不确定先问用户；用真实工具/界面验证，发布后下载实物实跑（R52–R54）。
- 用户的操作指令（如停构建）立即执行；提交前清 CRLF、不提交游戏文件；重要节点写工作日志（R55–R58）。

---

## 附：排障速查（执行时先查这里）

| 症状 | 第一嫌疑 |
|---|---|
| 启动即崩在 Java 类初始化 | 初始化顺序（Nimble onload 先于 game init） |
| 混合型模组的钩子库加载失败（`could not load libXXX.so`） | AOT loader 候选列表没加入新库（`husk-tl-aot.c` 的 `candidates[]`） |
| 转换时 `link failed: imported symbol ... First few: ___xxx_chk` | bionic shim 缺 FORTIFY 检查函数（在 `converter/bionic-shim.c` 补 `__xxx_chk`） |
| x64 翻译完约 9 万函数后崩（0xC0000005） | 包名不一致→OBB 路径错；或缺 bionic FORTIFY 函数 |
| 退出码 0xC0000139"缺 DLL" | 实为缺 win-manifest（comctl32 v6） |
| 有声音、能交互、画面全黑 | 呈现纹理未分配存储（拷贝成空操作，采样恒黑） |
| 快捷键偶发失效 / "slot N is not a seed packet" | 板级偏移或 vtable 白名单沿用了旧构建的值 |
| 植物预览正常但十字标记缺失、错位或亮度无效 | 先查 `grid_valid`，再查 `placement_known/allowed` 和 `cross`；重新取证 LawnApp/Board getter 及放置服务、分配器、判定函数、vtable、网格检查的目标地址，最后查宿主亮度绘制（R69） |
| iOS 找不到崩溃报告 | 崩溃路径用了 `_exit`，系统视为正常退出 |
| 画面拉伸糊、有锯齿 | 启动探针失效→surface 锁启动尺寸；需超采样+降采样 |
| CI `cancelled` 且无失败步骤 | infra 排队超时，执行 S3 重试协议并计数 |
| 仓库里脚本 `Permission denied`（Linux runner） | Windows 上提交丢失可执行位，`git update-index --chmod=+x` |
| 上传的资产名中文被截断 | GitHub 资产名不支持非 ASCII，改 ASCII 名并同步 JSON `inputs.apk_asset` |
| 从 push 到 Actions 没触发 | workflow 的触发条件/分支不匹配，检查 `on:` 配置 |
| 提交后脚本模式匹配全挂 | CRLF 混入，提交前去 `\r` 并禁 autocrlf |
| 换改版后全面异常 | GUEST 地址表未重定位——回到 F1 |

---

## 八、版本与持续沉淀

本 Skill 当前版本为 **2.1.0**。首次移植后，用户在原对话中确认的新需求可触发 [PvZ2-Tunnel-Update](../pvz2-tunnel-update/SKILL.md)，将经过验证的修改回写本 Skill、需求总表和受影响模板。保持 R01–R58 历史原意与证据，新增规则从 R59 持续编号；冲突规则明确标注当前适用关系。

| 版本 | 变更 |
|---|---|
| 2.1.0 | 新增 R69 Windows 植物指针预览与十字亮度、光标专属地址重定位及双输入路径关卡验收。 |
| 2.0.0 | 五问门禁、Slim 默认、Myth 混合型取证路线、5/10/5/30/5 重试协议、LegendEX 五页设置验收、双平台同版本正式发布、双语安装模板和更新 Skill 联动。 |
