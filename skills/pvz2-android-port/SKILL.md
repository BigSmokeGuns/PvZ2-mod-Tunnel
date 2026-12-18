---
name: pvz2-android-port
description: 把安卓版《植物大战僵尸2》改版（数据型/补丁型/混合型模组）移植到 iOS 与 Windows 的一套可重复执行流水线。开工前先向用户问清三件事（mod 原作者、产物是否包含 APK/OBB、是否创建 GitHub 仓库），再按 S0 信息收集 → S1 通用文件准备 → S2 构建配置 → S3 构建与调试 → S4 文档生成 → S5 仓库创建 → S6 验收 逐阶段执行，每阶段有门禁。覆盖 ELF→Mach-O 静态重链接、GUEST 地址重定位、启动链路排障、双平台产物与发布、验收清单。触发词：PvZ2 移植、植物大战僵尸2 移植、改版移植、安卓转 iOS、安卓转 Windows、ELF 转 Mach-O、AOT 静态重链接、GUEST 地址重定位、pvz2-android-port。
---

# PvZ2 安卓改版 → iOS / Windows 移植流水线

> 来源：Thyme-Darwin（BigSmokeGuns）+ 上游 Reflourished-Darwin（oenderg）项目经验总结，
> 以及 MYTH（PvZ2 MYTH 1.0.myt）移植实践。
> 方法论详见 `docs/DEVELOPMENT-EXPERIENCE.md`。
> **用户全程要求**已单独成表：`references/USER-REQUIREMENTS.md`（R01–R58，含验收标准、Thyme 落点与换改版复用清单）；文末「七、用户要求基线」是它的压缩版。

本 Skill 把移植过程固化为**可重复执行的流水线**。它分两条轨道：

- **轨道 A（通用文件）**：与具体改版无关、可直接复用的一整套基础设施（`converter/` 转换器、
  `runtime/` 运行时与宿主、`scripts/` 构建/发布/校验脚本、`docs/` 架构文档、`build.sh`、
  工作流模板）。这些在仓库里维护一份，新改版直接取用。
- **轨道 B（改版配置）**：每个改版独有的少量参数（改版名/作者、包名/OBB 名/版本、
  各库 SHA-256、地址锚点、README 与发布说明）。它们全部由数据文件驱动，
  **不写死在通用代码里**。

---

## 零、开工前必须先问用户三件事（不可跳过）

建任何一个改版移植仓库、跑任何构建之前，**必须先向用户确认**以下三点。
问的时候给默认值并把默认值解释清楚，用户可选择自定义。

### 问题 1：这个 mod 的原作者是谁？

用途：写入 README、仓库描述、release notes 的致谢与作者信息，**区分"mod 原作者"与"移植作者"**。

- 必须记下：**mod 名**、**原作者（一位或多位，按署名顺序）**、可选来源链接（如 B 站/论坛）。
- 若原作者与移植作者是同一人，也要在 README 里写清。
- 若用户不确定，要求其给出最少可确认的信息；不要编造。

### 问题 2：iOS 和 Windows 版本构建出的软件，是否包含原版 APK 和 OBB？

- **选"包含"（Full 版）**：`.ipa` / `.zip` 里直接打包 APK + OBB，开箱即玩；体积大（OBB 约 1 GB 起）。
- **选"不包含"（Slim 版）**：产物只含移植代码，**不含任何 APK/OBB**；
  **用户第一次打开 App 时，必须引导用户自行导入自己的 APK 和 OBB 文件**（应用内文件选择器
  `UIDocumentPicker` + SHA-256 校验），导入后才能进入游戏。
  - iOS 侧：`PVZ2GameImporter` 实现（`runtime/tools/pvz2-ios.m` 已就绪）。
  - Windows 侧：程序旁放 `Game/pvz2.apk` 与 `Game/<obb名>`，程序首次启动时复制到工作目录。
  - **合规默认推荐 Slim**：公开仓库 / 公开分发时不得含 EA 资源。
- 两种形态的差异写进 workflow 与文档；**默认值取用户的选择，不要擅自替换**。

### 问题 3：是否需要创建 GitHub 仓库（用于 Actions 构建 / 发布）？

- **选"要"**：后续 S5 会创建仓库、推送代码、建 `build-inputs` 草稿 release（上传 APK/OBB 供
  CI 读取）、触发工作流；README 与仓库描述里要区分"不同版本及各自作者"。
- **选"不要"**：只产出本地构建配置与文档，不碰网络；把「仓库创建」这一步留给用户。

> 完成这三问之前**不要写任何构建脚本或开始构建**。这三问的答案决定后续每一条分支路径。

---

## 一、适用场景

**适用（满足全部）：**

1. 目标是《植物大战僵尸 2》**国际版**的安卓改版（APK + OBB 形态），改版属于**数据型、补丁型或二者混合**：
   - 数据型：只改 OBB 内 RSB/RTON/PTX/PAK 等资源；
   - 补丁型：直接修改游戏库（如 `libPVZ2.so`）；
   - 混合型：既有直改的库，又有独立钩子库（如 `libPVZ2EVO.so` / `libTonyProject.so`）运行时 hook。
2. 目标平台为 **iOS（15.5+，免越狱、免 JIT）** 与 **Windows（x64，免模拟器）**，可选 macOS（Apple 芯片）。
3. 接受"不碰引擎"：不重写游戏逻辑、不做资源格式转码（RSB/RTON/PTX 保持安卓原样）。
4. 拥有改版的**合法自用副本**（APK + OBB），并接受游戏文件不入库、不分发。

**不适用（任一命中即停）：**

- 目标是重制/重写引擎、跨平台联机、内购、安卓↔iOS 存档迁移；
- 目标是官方正版移植或任何含分发 EA 原始资源的交付；
- 改版更换了引擎世代导致 OBB/RTON schema 与基座不兼容（先做 schema 适配评估，不在本 Skill 范围）；
- 期望"一次移植、永久有效"——换基座版本或换改版都要重做地址重定位（见能力边界）。

**额外信息收集（S0 细化，可在三问之后补充）：**

- 改版包名、`versionName`、基座版本（取证：`libPVZ2.so` 内 `Draper client version set to: <ver>`）
- 改版形态（补丁型 / 钩子型 / 混合型）、有无 CDN
- 目标平台优先级（iOS / Windows）与最低系统版本
- 仓库归属与可见性（公开 / 私有）、仓库名（`<Mod>-Darwin` 风格）

---

## 二、可重复执行流水线（S0–S6）

每个阶段都有**门禁（gate）**：没过门禁不进入下一阶段。

### S0 信息收集与决策锁定

- [ ] 向用户问清**零节的三件事**并记录答案（原作者 / 是否含 APK+OBB / 是否建 GitHub 仓库）。
- [ ] 采集改版标识：包名、`versionName`、`versionCode`、OBB 名、基座版本、模组形态、有无 CDN。
- [ ] 计算 APK / OBB 的 SHA-256 与体积；列出 `lib/arm64-v8a/*.so` 清单与哈希。
- [ ] 决定平台与优先级、是否 slim。
- **门禁**：三问答案 + 改版标识四元组（包名/版本/OBB 名/基座版本）已书面确认，无未决项。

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
- [ ] `data/hooks-<version>.json`：补丁型 `{"hooks": []}`；钩子型填烘焙表。
- [ ] 跑 `scripts/gen-game-header.py` 重新生成 `runtime/tools/pvz2-game.h`（包名/OBB 名/标题/哈希的同源出口）。
- [ ] 若仓库含旧改版名残留：用 `grep -ri` 全仓扫描并逐个参数化（包括窗口类名、注册表键、
      AppUserModelID、Discord/更新 URL），**注意"玩家看不见但机器看得见"的雷**（包名、OBB 目录、通配符）。
- **门禁**：`scripts/check-repo.sh` 通过；`grep` 无旧改版名残留；`gen-game-header.py --check` 一致。

### S3 构建与调试（按 F0–F6 阶段，同原口径）

详细阶段与门禁见「三、核心能力」与「六、验收清单」。
关键产物：

- `build.sh` 负责转换与打包；`--slim` 时不含 APK/OBB（**与 S0 的 Q2 选择联动**）。
- 构建走 GitHub Actions：macOS runner 出 iOS/Mac；交叉出 Windows。
- 调试顺序按「排障速查」表；崩溃拿 `.ips` 前不需要乱改。

**门禁**：Windows 能进主界面并过教程关；iOS 能安装启动（slim 时导入流程可用）。

### S4 文档生成（README / 仓库描述 / 发布说明）

由 S0 的答案**自动生成**，不要手写后再忘改：

1. **README（双语）**：必须区分并写明——
   - **mod 原作者**（来自 Q1）；
   - **移植作者 / 移植仓库**（本人）；
   - **本次移植的版本**、**游戏版本**、**支持的平台**；
   - **slim vs full 的差异与导入说明**（来自 Q2）。
   模板见 `templates/README.template.md` / `README.zh-CN.template.md`，
   用 `templates/render-readme.py <answers.json> <out-dir>` 一键渲染（占位符说明见 `templates/PLACEHOLDERS.md`）。占位符：
   `{{MOD_NAME}}`、`{{MOD_AUTHOR}}`、`{{HOST_AUTHOR}}`、`{{GAME_VERSION}}`、`{{APP_VERSION}}`、
   `{{PLATFORMS}}`、`{{INCLUDE_GAME_FILES}}`、`{{SIZE}}`、`{{REPO_URL}}`、`{{LICENSE}}`。
2. **仓库描述（About）**：一句话，如 `PvZ2: <Mod> on iPhone, iPad, Mac and Windows (no jailbreak, no JIT)`。
3. **release-notes/<version>.md**（双语）：更新点 / 用法 / 下载表 / 日志位置 / 反馈渠道。
4. **`data/game-*.json` 之外的"游戏描述"字段**：`notes` 数组里写清原作者与来源，便于自动生成
   不用重复采集。

**门禁**：README 同时含「原作者」与「移植作者」两行、两个平台、一个版本号；slim/full 与 Q2 一致。

### S5 仓库创建（仅当 Q3 = 要）

- [ ] `gh repo create <owner>/<Mod>-Darwin --public`（或 private），设 About 描述（来自 S4）。
- [ ] `git remote add origin` + `git push -u origin main`。
- [ ] 建名为 **`build-inputs`** 的 **draft release**，上传 APK + OBB 两个资产
      （资产名必须与 `data/game-*.json` 的 `inputs` 一致；**GitHub 会丢弃非 ASCII 资产名字符，
      建议用纯 ASCII 名，例如 `1.0_<slug>.apk`**）。
- [ ] 触发 `MYTH for ...` 式的主工作流（或等价名）；若先跑 Windows，先跑 `ANGLE for Windows`。
- [ ] 发布：`publish-ios.yml` → release；Windows 用 `windows-*.yml`。

**门禁**：Actions 首轮验证通过；`build-inputs` 资产名与 JSON 的 `inputs.apk_asset` 完全一致。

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
| **三问答案**（S0） | 原作者 / 是否含 APK+OBB / 是否建 GitHub 仓库 | 决定整个流水线的分支路径 |

### 4.2 环境要求

- 构建：GitHub Actions 的 macOS runner（iOS/IPA）+ Linux runner（llvm-mingw 交叉出 Windows）。
  开发机可以没有 Xcode/MSVC——本地只做静态分析、Python 工具与代码修改。
- 工具链：地址重定位工具集、转换器、构建自检脚本、仓库清洁门禁脚本。
- 凭据：仅 CI 自身 token 读取草稿 release；**游戏文件绝不进 git**。
- 通用文件清单（S1）已备齐；每个改版只需新增 `data/game-<版本>.json`、`.github/workflows/` 里少量命名。

### 4.3 输出规范（产物命名沿用旧版）

| 产物 | 形态 | 命名 |
|---|---|---|
| iOS | 免越狱可签 `.ipa`（推荐 slim 壳：不含 APK/OBB，应用内引导导入 + SHA-256 校验；Full 版仅供自用） | `PvZ2-<改版名>-<app版本>-iOS.ipa` |
| Windows | 便携 zip（游戏文件放同级 `Game/`）或安装器；x64 可玩（首启重编译属正常耗时） | `PvZ2-<改版名>-<app版本>-Windows-x64.zip` |
| macOS（可选） | `.dmg` | `...-macOS.dmg` |
| 发布载体 | 一个 app 版本一条 GitHub Release，双平台文件同 tag；先到建 draft，齐全后公开 | tag `v<app版本>` |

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
| 钩子型模组 | 需额外"钩子录制 → 烘焙表"步骤；无表则游戏画不出一帧 |
| 有 CDN 的改版 | 保留 CDN 路径与缓存回退逻辑；无 CDN 必须改 OBB 本地投递 |
| 本机无 Mac/MSVC | 一切产物构建走 CI；本地只做静态分析（这是常态，不是缺陷） |
| CI `cancelled` 无失败步骤 | 视为 infra 排队超时，重发即可，不当编译失败处理 |

**许可证边界**：若上游为 GPL-2.0（如 Reflourished-Darwin），派生仓库与分发产物必须 GPL-2.0 并附源码。
本 Skill 定义本身可独立分发，但实施项目须自查许可证传染。

---

## 六、验收清单

### A. 资料与合规（先过，不过不发布）

- [ ] **三问答案已记录**：原作者写进 README；APK/OBB 形态与 Q2 一致；GitHub 仓库按 Q3 处理。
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
- [ ] **slim 版（Q2=不包含）**：产物内无任何 APK/OBB；无游戏文件时引导导入流程可用，
      SHA-256 不匹配的文件被拒绝；导入后即玩。
- [ ] 图标/显示名/包名/OBB 名全一致；标题栏、任务栏、快捷方式均为改版图标。

### D. 内容与性能（F5/F6 门禁）

- [ ] 逐世界抽查关卡 + 时空风暴首关 + 随机支线关：无缺图块、无静音、无默认动画、无"未知 ID"回退。
- [ ] 改版特有内容（植物/僵尸/关卡）全部可达。
- [ ] 关键关卡帧率 ≥ 同设备官方同基座的 90%。
- [ ] 发布前**真机截图人工比对**通过（CI 全绿不算数）。
- [ ] 仅新建档可玩（不做存档迁移），存档目录在约定的数据文件夹内。

### E. 发布（出门条件）

- [ ] 一个版本一条 release，Windows zip + iOS ipa（+macOS dmg）同 tag；draft 合并机制工作正常。
- [ ] 文件名以平台结尾；版本自洽（IPA 内版本 == 仓库 VERSION == tag）。
- [ ] README/仓库描述**区分了 mod 原作者与移植作者**、写明了版本与平台（Q1/Q3）。
- [ ] Release notes 双语完整（更新点/用法/下载表/日志位置/反馈渠道）。
- [ ] 安装文档覆盖签名方式与首次启动导入步骤；README 的 Status 反映真实状态。

---

## 七、用户要求基线（Thyme 全程要求，换改版时逐条对齐）

> 完整版：`references/USER-REQUIREMENTS.md`（R01–R58：用户原意 / 验收标准 / Thyme 落点 + 逐条验收清单）。
> 这里是压缩版；执行任何移植任务前先按这 8 组对齐，不要在用户没要求的地方自作主张，也不要漏掉用户已经明确要过的东西。

### A. 路线与边界
- 平台：iOS（优先）+ Windows x64 可玩；免越狱、免 JIT、免模拟器（R01）。
- 不碰引擎、不转码资源（R02）。
- 公开仓库/文档不得含游戏解包文件或游戏直链；产物默认 slim，玩家自带 APK/OBB（R03/R04）。
- 许可证随上游（GPL-2.0 + 源码）；补丁静态可 diff；工具幂等；构建全走 CI（R05–R08）。

### B. 命名 / 品牌 / 图标
- 改名规则：`Reflourished`→`Thyme`（有空格留空格、无空格不加），`rfl`→`thy`（R10）。
  显示名 `PvZ2 Thyme`、类名 `PvZ2Thyme`、文件 `PvZ2-Thyme-…`、包名/OBB 名用改版本体名。
- 保留描述上游真实库的注释（R11）。
- 图标用改版图标，覆盖 exe、设置程序、标题栏、任务栏、发布页（R12）。
- 「回退到 0.1.0」= 名字/图标/功能范围回退，不是丢弃已做完的启动适配（R13）。

### C. Windows 体验
- 窗口大小可锁不拉伸；抗锯齿强度可调且立即生效（R15/R16）。
- 快捷键全部可用、可自定义、关卡内标按键（R17）；全黑是阻断 bug（纹理未分配存储，R18）。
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
- 一个版本一条 release：zip + ipa 同 tag，先到 draft、齐了才公开（R37）。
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
| iOS 找不到崩溃报告 | 崩溃路径用了 `_exit`，系统视为正常退出 |
| 画面拉伸糊、有锯齿 | 启动探针失效→surface 锁启动尺寸；需超采样+降采样 |
| CI `cancelled` 且无失败步骤 | infra 排队超时，直接重新 dispatch |
| 仓库里脚本 `Permission denied`（Linux runner） | Windows 上提交丢失可执行位，`git update-index --chmod=+x` |
| 上传的资产名中文被截断 | GitHub 资产名不支持非 ASCII，改 ASCII 名并同步 JSON `inputs.apk_asset` |
| 从 push 到 Actions 没触发 | workflow 的触发条件/分支不匹配，检查 `on:` 配置 |
| 提交后脚本模式匹配全挂 | CRLF 混入，提交前去 `\r` 并禁 autocrlf |
| 换改版后全面异常 | GUEST 地址表未重定位——回到 F1 |
