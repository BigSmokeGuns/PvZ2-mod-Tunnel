# Thyme-Darwin 项目开发经验总结

> 对象：`BigSmokeGuns/Thyme-Darwin`（PvZ2: Thyme 的 iPhone / iPad / Mac / Windows 移植）
> 及其上游 `oenderg/Reflourished-Darwin`、伴生私有仓库 `BigSmokeGuns/Thyme-AT`。
> 整理日期：2026-12-16。全文标注 **【事实】**（可在提交、文档、日志中直接查证）与 **【推断】**（基于事实的合理推断，非原作者明示）。

---

## 0. 资料范围与缺失声明

### 0.1 已核对的资料【事实】

| 资料 | 内容 | 获取方式 |
|---|---|---|
| Thyme-Darwin 公开仓库 | README（中英双语）、`docs/ARCHITECTURE.md`、`GAME-NOTES.md`、`NEW-GAME-VERSION.md`、`TESTING.md`、`RELEASING.md`、release notes v0.2.0–v0.2.2、`CLAUDE.md`、`AGENTS.md` | GitHub 网页 + REST API |
| 提交历史 | `thyme-0.1.0` 分支共 **382 条提交**（2026-10-23 → 2026-12-14）；作者分布：oenderg 300 / github-actions\[bot\] 37 / AliceRumia 36 / BigSmokeGuns 6 / Önder 3 | GitHub API 分页统计 |
| Release | v0.1.0（双平台 prerelease）→ v0.1.1 → v0.1.2 → 回退命名版 v0.1.0 → v0.2.0 → v0.2.1 → v0.2.2（Windows 为主） | Releases 页 |
| 上游 Issues | Reflourished-Darwin #36（选种子屏 FPS 骤降，17 条评论）、#45（Windows 关卡崩溃）、#48（Mac 内存崩溃）、#49（即时使用物品无准星，至今 open） | GitHub API |
| Thyme-AT 私有仓库 | `tools/relocate/`（7 个 Python 模块：aarch64/guestelf/matcher/vtables/anchors/resolve/verify）、`docs/reports/f1-guest-map.md`、ADR-0001/0002、PORT-PLAN、PORTING-PLAYBOOK、PORTING-PROMPT-PLAYBOOK、spec/0001 | 本机凭据调 API + 本地工作区 |
| AI 对话沉淀 | 本地 `.workbuddy/memory/2026-12-14.md`（约 500 行 agent 工作日志，记录 2026-12-14 全天移植会话）；两份 Playbook 均自述"从历代聊天记录提炼" | 本地工作区 |

### 0.2 缺失 / 不可得的范围【事实】

1. **原始 AI 对话记录未归档进任何仓库。** 公开仓库里与 AI 相关的只有 `CLAUDE.md`（一行，指向 AGENTS.md）和 `AGENTS.md`（Agent 工作指引）。Thyme-Darwin **关闭了 Issues、无 PR、未开 Discussions**（API 确认 `has_issues=false`、PR 搜索 0 条、Discussions 404）——因此**不存在公开的 issue 讨论 / PR 评审 / 论坛式 AI 对话记录**。可见的"AI 对话记录"仅限本地 memory 日志与 Playbook 中引用的"历代聊天记录"摘要，**逐轮对话原文不可得**。
2. **上游 oenderg 的开发过程只有提交信息与文档**，是否有 AI 辅助、用什么工具、提示词是什么，均无公开痕迹。本报告不对此下断言。
3. **真机验证记录不完整**：README 明言"Running on a device **not yet tried**"（指 Thyme-Darwin 的 iOS 真机）；本地日志显示 iOS 产物已构建、曾排查过一次 iPadOS 闪退（PAC 坏指针），但没有完整的真机游玩验收记录。Windows 侧验证较充分（RTX 4060、60 fps、冒烟测试、截图比对）。
4. **Thyme 模组本体（Tony 等人）的开发过程**不在分析范围——我们只看到其产物（APK/OBB）与技术特征。
5. 本地 memory 日志只覆盖 **2026-12-14 至 12-15**（移植冲刺两天）；12-15 之后如有工作未记录。Playbook 中"历代聊天记录"（含需求讨论、grill 决策会话等）只有提炼结果，无原文。

---

## 1. 项目目标与背景

### 1.1 背景【事实】

- **Thyme（百里香）** 是 B 站 UP 主"某个Tony、千亿_JK、华人天下游"制作的《植物大战僵尸 2》**国际版数据/补丁型模组**：包名 `com.ea.game.pvz2_thy`，`versionName=1.0.thy`，`versionCode=713`，基座为 **PvZ2 国际版 10.0.1**（`libPVZ2.so` 内字符串 `Draper client version set to: 10.0.1`）。APK 约 43–45 MB（含 arm64 `libPVZ2.so` 40.5 MB），OBB 约 870–912 MB（PopCap RSB v4 容器）。模组把改动**直接打进 `libPVZ2.so`**，没有独立模组库。
- **Reflourished-Darwin**（oenderg，GPL-2.0）先行完成了同类工作的最难部分：把另一款 PvZ2 改版（Reflourished，有独立 `libRFLib.so` + 452/453 个运行时钩子 + CDN 内容）移植到 iPhone/iPad/Mac/Windows，"no jailbreak, no JIT, no emulator"。
- **Thyme-Darwin**（BigSmokeGuns，2026-12-14 建仓，fork 自 Reflourished-Darwin）目标：把 Thyme 1.0.thy 移植到 iPhone、iPad、Mac 和 Windows。README 明确三不：**不越狱、不 JIT、不用模拟器**。

### 1.2 目标与成功判据【事实】

- 输出：可自签安装的 `.ipa`（iOS 15.5+）、Windows x64 便携版（可选 macOS）。游戏文件不随仓库分发——iOS 侧后来定为 **slim 壳（约 20–60 MB）+ 玩家自导 APK/OBB**，Windows 侧 zip 不含游戏、放 `Game/` 文件夹。
- 移植验收（固化于 PORTING-PLAYBOOK）：内容完整无"未知 ID"回退；无缺图块/静音/默认动画；关键关卡帧率 ≥ 同基座官方 90%；仅新建档（不做跨平台存档迁移）。
- 合规红线：**EA 资源不入库**（apk/obb/ipa/pak/ptx/rton/pam 及解包产物），只入结构描述；GPL-2.0 传染，分发附源码；成品仅个人研究使用。

### 1.3 时间线概览【事实】

| 时间 | 事件 |
|---|---|
| 2026-10-23 | 上游 Reflourished-Darwin "feat: initial public release" |
| 2026-10 → 11-28 | 上游密集迭代：Windows x64（ScarletNX）、输入/光标修复、Sparkle 自动更新、AltStore 源、issue 表单工作流，至 v1.5.7 |
| 2026-12-10 | 上游最后两条提交（x64 改用 ScarletNX 原生重编译器，不依赖 LLVM） |
| 2026-12-14 04:02 | Thyme-Darwin 建仓（fork） |
| 2026-12-14 白天 | 本地会话：包体取证 → ADR-0001 → 发现 iOS 10.0.1 解密包失传 → ADR-0002 转向 → F0 参数化 + F1 地址恢复 + fork 适配 |
| 2026-12-14 下午 | CI 首跑三次后全绿；Windows x64 出可玩版（"15:35 能玩了"）；发布模型改"一版本一条 release"；v0.1.1/v0.1.2 |
| 2026-12-14 晚 | 用户要求回退 0.1.0 + 全局改名 Thyme → 新分支 `thyme-0.1.0`；补 x64 bionic；修包名；v0.1.0 双平台 prerelease → 0.2.0/0.2.1/0.2.2 |
| 2026-12-15 凌晨 | 0.2.2 黑屏修复；双语 README；iOS 改 slim 导入形态；沉淀 PORTING-PLAYBOOK / PORTING-PROMPT-PLAYBOOK / SKILL |

**【推断】** Thyme 侧移植本质上是**一天冲刺**（12-14），且明显由 AI agent 会话驱动（本地 memory 日志逐步记录了每个决策点、构建号、修复提交）；0.2.x 的三个版本是同一天晚间的快速打磨次。

---

## 2. 架构 / 方案演进

### 2.1 两条路线：ADR-0001 → ADR-0002【事实】

**ADR-0001（2026-12-14 上午，已作废）**："数据移植 + 整包重签"。以官方 iOS 10.0.1 解密 IPA 为宿主，把 Thyme 的数据层重建为 iOS 可读资源（RSB/RTON/PTX 工程、ETC→PVRTC/ASTC 贴图转码、同名覆盖），必要时 LIEF 静态补丁 Mach-O，整包重签。Windows 后置（模拟器）。

**作废原因**：iOS 端 10.0.1 存在窗口只有约十天（2022-09-30 推 10.0.2、2022-11-02 推 10.1.1），解密存档接近失传；用户实测无法获得；未越狱设备不能自行 dump。前提被证伪，全部后续（RSB 写入器、PTX 转码、同名覆盖、重签）无法验证。

**ADR-0002（同日，采纳）**："自带宿主 + ELF→Mach-O 静态重链接"。直接采纳 Reflourished-Darwin 已验证的架构，以 Thyme 1.0.thy 为输入做平行移植：

```
APK 的 lib/arm64-v8a/*.so ──converter/──► Mach-O dylibs（+ .facts 符号映射）
宿主 app（pvz2-ios.m / pvz2-macos.m / pvz2-windows.c）
  └── runtime/（loader、bionic libc、JNI 无 Java VM、EGL/GLES over ANGLE、OpenSL ES 音频）
        └── husk-tl-pvz2.c（游戏驱动：GUEST 地址、启动顺序、JNI 契约）
              └── 游戏本体（被静态重链接的 libPVZ2 等）
```

### 2.2 各层要点【事实】（据 ARCHITECTURE.md 与本地文档）

- **Converter（`converter/aot-convert.py`）**：代码保持 ELF 原偏移（PC 相对寻址不变）；数据段迁入独立 `__GUESTDATA`（避开链接器把 `__got` 放前面破坏页对齐——Xcode 26 曾踩此坑）；ELF 重定位翻译成汇编表达式交给 `ld64` 生成 rebase/bind；`mrs tpidr_el0` 指向伪造线程块、x18（Apple 保留）走桩；输出 `.facts`（镜像内字节形式的符号名）+ manifest 供 `check-build.py` 校验。Thyme 侧实测输出：`libPVZ2.so` code 38.3 MB / data 2.97 MB、22529 处 tpidr、90417 处 code→data、206273 rebases、7177 binds、14403 处 x18、36932 处改写，`check-build` ok，**0 baked hooks**（Thyme 无钩子表）。
- **Runtime**：派生自 Husk（通用 Android 翻译层），只留 PvZ2 需要的部分。bionic libc 差异（`/sdcard/...` 映射进数据目录、线程、`sysconf`、`/proc`）、JNI 用 C 表回答约 130 个 Java 侧方法、ANGLE（Metal 之上）跑 GLES、OpenSL ES 出声。
- **Driver（`husk-tl-pvz2.c`）**：控制安卓式启动顺序（库→构造器→`JNI_OnLoad`→Nimble→`Native_GameAppInitialize`→生命周期→前台）；GL 线程独占进游戏；生命周期映射（切后台存档停画）；提醒/导入导出/输入/屏幕尺寸的宿主钩子。**所有对游戏的调用经守卫，错地址变成日志而不是崩溃。**
- **Windows**：ARM64 直跑；x64 由 **ScarletNX** 首启时把 ARM64 代码重编译为 x86-64（只认 Clang；上游 12-10 改为其原生重编译器，不依赖 LLVM）。
- **iOS**：免 JIT 的关键就在 AOT 静态重链接——"设备上没有任何东西写代码"。最终形态是 **slim ipa + 应用内 `UIDocumentPicker` 引导导入玩家自己的 APK/OBB + SHA-256 严格校验**（`PVZ2GameImporter`）。

### 2.3 Thyme 与上游的差异（决定工作量）【事实】

| 维度 | Reflourished 1.5.0 | Thyme 1.0.thy | 影响 |
|---|---|---|---|
| 基座世代 | 1.4.2 构建（2022-01-05，versionCode 675） | 10.0.1（2022-05-13，versionCode 713） | 驱动里 GUEST 地址全部重找 |
| 模组代码形态 | 独立 `libRFLib.so`，453 钩子运行时 hook | 直接改 `libPVZ2.so` | 钩子烘焙不需要，`hooks-1.0.thy.json=[]` |
| 内容分发 | CDN 增量 | 无 CDN，全在 OBB | 关 CDN 路径；OBB 本地投递（`Game/`、`husk-obb-win.c`） |
| 符号 | 有 `.facts` | 无 `.symtab`（8071 条 dynsym 全是 libc/OpenSSL/JNI） | 只能二进制对比定位函数 |
| 两库关系 | — | 字符串交集 96%，函数逐字节相同仅 7.8% | 同世代不同构建，不能直接抄地址 |

### 2.4 Thyme 侧版本形态演进【事实】

1. **v0.1.x**：首次可玩（Windows x64 + iOS full ipa）；修四次启动崩溃；CI 提速（Windows 构建迁 ubuntu-24.04 交叉编译，iOS 迁 macos-15-intel）。
2. **回退重发 v0.1.0**：按用户要求回退到 0.1.0 功能集 + 全局改名（Reflourished→Thyme、`rfl`→`thy`），但**保留 Thyme 启动适配**（bionic/JNI/OBB/包名）——"回退"实为"0.1.0 的名字与功能范围 + 0.1.1 的适配修复"。
3. **v0.2.0**：窗口大小锁定、超采样、设置小程序（`PvZ2 Thyme Settings.exe`）、全中文化、Thyme 图标。
4. **v0.2.1**：快捷键修复（暂停注册表偏移、vtable 白名单）、16-tap GPU box 降采样抗锯齿（可调强度）、移除 Discord。
5. **v0.2.2**：黑屏修复（呈现纹理未分配存储）+ 中英双语 README。此后 iOS 转 slim 导入形态（与 Windows 对齐"自带游戏文件"）。

---

## 3. 关键决策

| # | 决策 | 依据 / 理由 | 标注 |
|---|---|---|---|
| 1 | **不碰引擎、不找 iOS 基座包**，走自带宿主 + AOT 静态重链接 | iOS 10.0.1 解密包失传（存在窗口约十天）；上游已验证此路线；引擎重写以人年计且不等价 | 【事实】ADR-0002 |
| 2 | **资源保持安卓 OBB 原样**，不做 RSB/RTON/PTX 转码 | 引擎自己读 OBB；转码会丢 Tony 打进 `.so` 的原生改动，schema 跨度风险高 | 【事实】ADR-0002 否决表 |
| 3 | **钩子表置空** | Thyme 是补丁型（直接改 `libPVZ2.so`），代码已在 text 段，无需烘焙钩子 | 【事实】game-1.0.thy.json |
| 4 | **游戏文件不入库**：放 fork 的草稿 release `build-inputs`，CI 用自身 token 读后即弃；对外发布 slim | GPL 与 EA 版权双重红线；草稿对非协作者不可见；玩家自导保证"仓库永远干净" | 【事实】check-repo.sh 门禁 |
| 5 | **构建全走 GitHub Actions**（macOS runner 出 IPA；ubuntu + llvm-mingw 交叉出 Windows） | 本机是 Windows，无 Xcode/MSVC；CI 内部下载 912 MB OBB 仅 90 秒，本机仅 50 KB/s | 【事实】memory 日志实测 |
| 6 | **发布模型：一个版本一条 release**，双平台文件同 tag，先到建 draft、齐了才公开 | 用户中途要求（停掉按平台分发）；避免"只有一半的版本"；`ipa-version.py` 做版本自洽校验 | 【事实】publish-release.sh |
| 7 | **x64 用 ScarletNX 首启重编译**而非整包预先转译 | ARM64 与 x86-64 不同 ISA，运行时翻译在 iOS 不可行但 Windows 可以；上游同方案 | 【事实】 |
| 8 | **命名规范**：显示名带空格（`PvZ2 Thyme`）、类名无空格（`PvZ2Thyme`）、文件名连字符、包名/ OBB 名用改版本名、**保留描述上游机制的技术注释** | 用户两轮澄清；改名失实注释会误导后人 | 【事实】memory 19:58/20:10 |
| 9 | **移除 Discord 状态**（Windows 0.2.1） | 用户需求；减少无关依赖 | 【事实】 |
| 10 | **iOS 改 slim + 应用内导入**（连 APK 也不打包） | 合规（公开仓库/产物不含游戏）+ 与 Windows 形态对齐；SHA-256 严格校验防错文件 | 【事实】12-15 04:30 会话 |
| 11 | 许可证 **GPL-2.0** | 派生自 Reflourished-Darwin（GPL-2.0），传染；不引入 AGPL 代码（可参考格式文档、自行实现） | 【事实】 |

**【推断】** 决策 1–3 是"技术可行性"驱动的硬决策（被动接受现实约束）；决策 4–10 是"产品/合规/迭代"驱动的软决策（用户在会话中逐步提出、经 AskUserQuestion 确认后落地）。两类决策的变更频率差异明显：架构（ADR-0002）定下后从未动摇，产品形态（发布模型、iOS 导入）一天内变了三次。

---

## 4. 主要技术难点

### 4.1 驱动 GUEST 地址重定位（最大工作量）【事实】

- 驱动硬编码 **38 个锚点**（`#define` 39 个名字含 1 宏；124 行是引用数不是锚点数）：26 代码 + 8 vtable + 2 结构体偏移 + 2 全局变量。
- 无 `.symtab`，不能按名解析。解法（`Thyme-AT/tools/relocate/`，纯标准库，约 1 分钟）：
  1. `.eh_frame` 恢复函数边界（ref 73181 / guest 76209，与 `.eh_frame_hdr` 的 fde_count 一致）；
  2. 同世代参照 `.so` 三段匹配：字符串种子 → 调用图位置投票 → 邻域签名（callee/caller）标签传播，得 25512 对；
  3. vtable 用 **Itanium RTTI 类名**精确命中（名→typeinfo→`vtable[-1]==typeinfo` 且 ott=0→vtable）；
  4. 全局变量用"读它的代码"多读者投票；
  5. verify：抹掉 PC 相对立即数后 difflib 比指令流，量化置信度。
- 结果：**36 高置信 / 2 中置信**（`LOW_MEMORY_WARNING` 0.897、`ORIENTATION_CACHE` 单读者），报告 `docs/reports/f1-guest-map.md` 每个地址带 ref/guest 值 + 证据 + 置信度。
- **坑**：共享全部基类实现的 vtable 会撞表（COIN 与 GEM），必须用 RTTI 名区分。JNI 契约**不用重算**（两侧 JNI 原生方法都由 `.dynsym` 按名导出）。
- 后续补坑：快捷键用的暂停注册表偏移是 `board+0x6d0`（上游 1.4.2 是 `+0x6c8`），vtable 白名单同理要按 RTTI 重找——**换改版/换基座，这批"游戏内部布局"地址全部作废**。

### 4.2 启动链路四连坑【事实】（F2，通用 checklist 来源）

| 停在哪 | 根因 | 教训 |
|---|---|---|
| `JavaClass` 构造器 | `findClass` 经全局 JavaVM 取 env，但 JavaVM 是 libNimble 的 `JNI_OnLoad` 存的；10.0.1 在**自己构造器里**就查类 | 初始化顺序必须是 `init(cxx)→init(nimble)→onload(nimble)→init(game)→onload(game)` |
| `on_svc`（host 崩） | 新补的 bionic 函数没进 x64 参数签名表，注册成"有签名但 sig=NULL"的桩 | 签名表覆盖所有补的函数；无签名一律退回 `zero_raw`（答 0），把崩溃变日志 |
| `RegisterNatives` | 广告 SDK `instance()→getClassLoader()→loadClass()` 三连未实现，null 上调用 | JNI 三连要完整实现 |
| （通过）`frames=458` | 剩余"未实现 JNI/HTTP 被 allowlist 挡"是噪音 | 联机/广告/追踪一律 0 值；内容都在 OBB |

### 4.3 Windows 工程坑（F3，按阻塞顺序）【事实】

1. 无 CDN 时 `package-zip.sh` 不投递 OBB → 宿主必须从 `Game/` 找 OBB 本地复制；
2. ANGLE DLL 不在 git，单独工作流产出；
3. 打包脚本默认 exe 名是上游 mod 名；
4. **包名一致性**：宿主与冒烟脚本硬编码 `com.ea.game.pvz2_rfl`（上游残留）→ Thyme 的 OBB 路径错 → 翻译完 90518 个函数后 `0xC0000005` 崩。这是"冒烟一直红"的最后根源；
5. x64 缺 bionic FORTIFY 函数（`atoll/difftime/__memcpy_chk/...`）；
6. mingw 链接缺 `win-manifest.o` → `0xC0000139` 貌似缺 DLL 实为缺 manifest（comctl32 v6）。

### 4.4 渲染与画质【事实】

- **锯齿根因**：`g_started` 读不到 MainMenu 探针（该 build 地址失效）永远 false → surface 永久锁在启动尺寸 → 非整数拉伸 + 无 mipmap。
- 解法演进：15 秒 fallback 判定启动 → 超采样（4.2MP 预算）→ **pbuffer + 16-tap GPU box 降采样**（真抗锯齿，1:1 逐像素精确），抗锯齿强度进设置。
- **黑屏经典陷阱（0.2.1→0.2.2）**：呈现四边形把帧 `glCopyTexSubImage2D` 进纹理，但纹理只 `GenTextures` 从未 `glTexImage2D` 分配存储 → 拷贝是 `INVALID_OPERATION` 空操作，不完整纹理采样恒黑；游戏本体（声音/输入/离屏渲染）全正常；冒烟只看日志帧数所以 CI 全绿也拦不住。**"有声音能交互但全黑"第一嫌疑就是纹理没分配存储。** 修复仅 +19 行。

### 4.5 iOS 侧【事实】

- **崩溃报告黑洞**：`on_crash` 打印后 `_exit(128+sig)` → 内核视为正常退出，iOS **永远不写 .ips**。修法：打完 pc/lr+10 帧+线程名后 `signal(sig,SIG_DFL); raise(sig)` 交还系统。线程名在建线程时记录（信号处理里不能调 `getname_np`，会取锁）。
- 一次真机闪退（iPadOS 26.7.3，0.035 s，PAC tag 坏指针）——教训是"**等 .ips 比猜快**"；后以 slim 导入形态 + 启动日志分段（`tl_log_line`）作为取证手段。
- 静音开关掐声音要把 `.ambient` 改 `.playback`；签名流程是"改 bundle → 整包重签 → 安装"。

### 4.6 工具链与 CI【事实】

- CRLF：Windows 上 Python `io.open` 与编辑工具会把 `.c/.md` 写成 CRLF，`case *" windows "*` 匹配全挂 → 提交前 `tr -d '\r'` + `git -c core.autocrlf=false commit`。
- `workflow_dispatch` 的 boolean 输入 `== 'true'` 恒假 → 用 `(inputs.publish == true || inputs.publish == 'true')`。
- `conclusion: cancelled` 且无失败 step = infra 排队超时（macos-15-intel 凌晨满载），直接重新 dispatch；**队列里有任务时不要改工作流文件**（在途运行会被 cancel）。
- 草稿 release 没有 tag，`/releases/tags/<tag>` 404，必须走 `/releases` 列表。
- 本机到 GitHub 仅 ~50 KB/s：大文件下载验证只能在 CI 做。

---

## 5. 问题处理方式

1. **证据驱动，拒绝猜测**【事实】：每个关键 bug 都有"日志/二进制/截图"三件套之一坐实——黑屏根因是日志+代码对照；锯齿根因是 `pvz2.log` 里"window 1748x983 / the game draws at 1748x983"但没有 "the game has started"；iOS 无 .ips 是先推翻"文件名大小写"假设再定位到 `_exit`。**"等 .ips 比猜快"** 被明文写进日志教训。
2. **守卫化（fail-closed / fail-soft）**【事实】：驱动对每次进游戏的调用有守卫（错地址=拒绝+日志）；无签名函数退 `zero_raw`；启动探针读不到用 15 秒平滑 fallback。把"崩溃"降级成"日志"，是启动期排错效率的关键。
3. **分层测试**【事实】：CI 冒烟（首启翻译 + 二启缓存 + 更新玩家，断言日志有帧 + 无 unresolved import）→ 像素比对（有 baseline 时 ≥90%）→ 设备人工清单（启动/教程关/单世界/时空风暴/商店/图鉴/后台切换/30 分钟）→ **发布前真机截图**（CI 全绿也可能黑屏）。
4. **issue 驱动（上游）**【事实】：#36（FPS 骤降）拖了 17 条评论、横跨多个版本，最终以"合并每指移动事件、一次 drain 一动"收口；#45 崩溃定位到"guest 块需按 Android 尺寸类分配，越界一字节就杀进程"；#49（准星）仍在 open。模式：bug 表单（要日志+存档）→ 复现 → 根因提交信息里写透 → 关联 issue 编号。
5. **用户反馈驱动的快速迭代**【事实】：12-14 一天内用户至少提出 5 轮需求（三问题/图标/画质/快捷键/中文化、发布模型、回退+改名、iOS 导入形态、仓库清洁），每轮都在当天或次日凌晨落地为提交/版本。中途需求变更时**先 AskUserQuestion 锁定口径**（如"回退是真回退还是只改名"），再动代码。
6. **回退与分支策略**【事实】：`thyme-1.0.thy`（0.1.2 修复版）与 `thyme-0.1.0`（回退命名版）并行保留，回退不丢适配修复；旧产物进 `work/backup-*` 目录。
7. **文档即时沉淀**【事实】：崩溃/陷阱当天写进 PORT-PLAN/PLAYBOOK 的"实测踩坑"表（格式：停在哪 / 根因 / 通用教训），使 checklist 随项目生长。

**【推断】** 这套问题处理方式是"agent 会话工作流"的典型形态：agent 不能无限试错（构建要排队 15 分钟、本机无编译器），所以被迫把每一轮失败的证据链记录完整、把防御性守卫写进运行时，反而形成了比一般逆向移植项目更系统的排错资产。

---

## 6. 迭代过程

### 6.1 上游 Reflourished-Darwin（约 2 个月，300 commits）【事实】

- 10-23 初版公开 → 11 月主战场：Windows 移植（llvm-mingw 交叉、后来 x64 首启翻译）、输入系统（8000 Hz 鼠标、每指合并移动）、光标/准星（#49）、性能（多边形裁剪跳过、FP 控制字每函数→每进入）、稳定性（#45 内存块尺寸类）。
- 配套工程化：Sparkle 自动更新（Mac/Windows feeds）、AltStore 源、发布说明自动化、bug/idea/port-request 三套 issue 表单 + 自动答复工作流、上游游戏热修监视（`watch-game.yml` 每 6 小时）。
- 提交信息风格：一行小写祈使句 + 括号注目的 + `(#issue)` 关联，几乎不写 body。**发布说明反而很详尽**（面向玩家的中文/英文双语）。

### 6.2 Thyme-Darwin（2 天冲刺）【事实】

- 12-14：取证 → 双 ADR → F0/F1 → CI 三跑全绿 → Windows 可玩 → 发布模型重构 → 0.1.1/0.1.2 → 回退改名 → 0.2.0/0.2.1/0.2.2。
- 12-15：黑屏修复确认、双语 README、iOS slim 导入形态（10 文件改动）、方法论三层沉淀（PLAYBOOK / PROMPT-PLAYBOOK / SKILL）。
- 版本节奏：0.1.0→0.2.2 共 6 个 release tag（其间删过 3 个旧的按平台分发的 tag），每个 release notes 用中文写"这次更新了什么 / 怎么用 / 全部改动 / 下载表"。

### 6.3 迭代节奏对比【推断】

| | 上游 | Thyme 移植 |
|---|---|---|
| 节奏 | 2 个月小步快跑，issue 闭环 | 2 天冲刺，会话内多轮需求变更 |
| 驱动力 | 社区 bug/idea | 单一用户（项目作者）+ AI agent |
| 质量闸 | issue 复现 + 冒烟 + 自动更新 | CI 冒烟 + 截图 + 用户本机试玩 |
| 文档 | ARCHITECTURE/GAME-NOTES/TESTING 很厚 | ADR + 两份 Playbook + memory 日志 |

两者共同点：**提交信息即文档**、每个修复可 diff、发布说明面向真实玩家。

---

## 7. 可复用经验与教训

### 7.1 方法论（一句话）【事实】

> 不碰引擎，也不找 iOS 基座包。把安卓改版的 `.so` 在构建期静态重链接成 iOS/Windows 能加载的二进制，再用自带"宿主 + 运行时 + 驱动"替安卓提供 JNI / libc / EGL / 音频 / 生命周期。资源保持安卓原样（OBB 由引擎自己读），只重做"运行时适配 + 驱动地址重定位"。

### 7.2 流程骨架：F0–F6 + 门禁【事实】

`F0 参数化 → F1 地址恢复 → F2 启动链路 → F3 Windows → F4 iOS → F5 内容回归 → F6 打磨`，每阶段有门禁（如 F1 门禁=Windows 能进主界面；F2 门禁=教程关能种能收）。**没过门禁不进下一阶段**——在构建排队 15 分钟的环境里，这是止损的核心纪律。

### 7.3 可迁移的硬经验（做下一个 PvZ2 改版移植时直接用）【事实】

1. **换改版 = 重做 F1**：GUEST 锚点、结构体偏移、vtable 白名单、暂停注册表偏移全部与构建绑定。工具在 `tools/relocate/`，报告模板在 `f1-guest-map.md`。
2. **补丁型 vs 钩子型模组**分流：直接改 `libPVZ2.so` → `hooks=[]`；独立 `libXXX.so` + 运行时 hook → 需要 `aot-hooks.py` 钩子烘焙（录制写入日志→hook 表）。**没有 hook 表，上游那条路的游戏一帧都画不出来。**
3. **启动崩溃四连**照抄 checklist（初始化顺序 / 签名表 / JNI 三连 / 噪音识别）。
4. **黑屏 = 纹理存储**；**偶发快捷键失效 = 内存布局偏移错**；**0xC0000139 = manifest**；**翻译完就崩 = 包名/OBB 路径或 bionic 缺函数**。
5. **包名是全局一致性问题**：宿主 C/M 文件、冒烟脚本、OBB 目录、game json 必须同源（`pvz2-game.h` 由 `gen-game-header.py` 从 game json 生成），杜绝手抄。
6. **合规工程**：`check-repo.sh` 门禁（禁解包产物 + 禁直链）；草稿 release 喂 CI；slim 产物 + SHA-256 校验导入。
7. **CI 卫生**：cancelled≠失败；队列中有任务不动工作流文件；boolean 输入双重比较；大文件只在 CI 验证。
8. **文档三层**：方法论（PLAYBOOK）→ 提示词（PROMPT-PLAYBOOK）→ Skill（SKILL.md 挂载入口）。陷阱表格式固定为"停在哪 / 根因 / 通用教训"，可持续追加。
9. **命名规范**：显示名带空格、类名无空格、文件名连字符、包名用改版本名；描述上游真实机制的注释保留（改了失实）。
10. **验证文化**：发布前真机截图；地址表每项带证据与置信度；工具链幂等可重跑对比。

### 7.4 教训（什么不该做）【事实/推断】

1. **不要把产品需求和架构决策混在一轮里改**【推断】：12-14 晚间"回退+改名+x64+提速"打包成一轮，导致 0.1.0 重发时踩了包名残留、bionic 缺失、通配符三连坑。架构（ADR-0002）稳定是这一天能出六个版本的前提。
2. **不要相信"CI 全绿 = 可发布"**【事实】：黑屏 bug 从冒烟眼皮底下过去（无 baseline 截图）。
3. **不要用 `_exit` 结束崩溃路径**【事实】：会吞掉系统崩溃报告。
4. **不要在全局替换改名时漏掉"不可见标识"**【事实】：包名 `pvz2_rfl`、smoke 通配符、图标缓存都是"玩家看不见但机器看得见"的雷。
5. **不要在本机硬扛构建**【事实】：本机 50 KB/s、无 Xcode/MSVC、ScarletNX 只认 Clang——182 MB 工具链下载都要 1 小时；把本机定位成"静态分析 + Python 工具 + 代码修改"是正解。
6. **前提要先证伪再铺开**【事实】：ADR-0001 按"能拿到解密 IPA"规划了整个资源工程体系，前提倒了全部作废；幸而转向快（同日 ADR-0002），沉没成本主要是一批文档。

---

## 8. 事实与推断对照（汇总）

| 结论 | 类型 | 主要证据 |
|---|---|---|
| 架构为 AOT 静态重链接 + Husk 运行时 + 驱动 | 事实 | ARCHITECTURE.md、ADR-0002、converter 输出日志 |
| 38 锚点 / 36 高置信 / 2 中置信 | 事实 | f1-guest-map.md、memory 日志 |
| 移植主体在 2026-12-14 一天完成 | 事实 | 提交时间戳、memory 日志逐时记录 |
| 移植由 AI agent 会话驱动 | 事实（本地）/推断（对外部观察者） | memory 日志、CLAUDE.md/AGENTS.md、Playbook 自述"从历代聊天记录提炼" |
| 上游是否用 AI 辅助 | 无证据，不下结论 | — |
| iOS 真机未完整验收 | 事实 | README "not yet tried"、日志仅一次闪退排查 |
| "回退 0.1.0"实为"名称/功能范围回退、适配保留" | 事实 | memory 20:40 "核心认知"段 |
| 决策分"技术硬决策"与"产品软决策"两类 | 推断 | 见 §3 |
| 分层测试 + 守卫化是排错效率来源 | 推断 | 见 §5 |

---

## 9. 对本仓库（PvZ2-mod-Tunnel）的引申

本仓库的姊妹文件 `skills/pvz2-android-port/SKILL.md` 将上述经验固化为可挂载的移植 Skill 定义（适用场景 / 核心能力 / 输入要求 / 输出规范 / 能力边界 / 验收清单）。两份文档都不含具体移植代码——方法论、流程与验收标准才是可复用资产；代码随目标改版与基座版本变化，应由 `tools/relocate/` 等幂等工具在具体项目里生成。


---

## 10. LegendEX 与 Myth 的后续经验（本轮补充）

以下内容基于移植工程的 README、源码、提交历史与报告核对。历史版本用于说明开发过程中形成的经验，当前规则以新版 Skill 与需求总表为准。

| 工程 | 已核实事实 | 对后续移植的规则 |
|---|---|---|
| [LegendEX-Darwin](https://github.com/BigSmokeGuns/PvZ2LegendEX-Darwin) | `runtime/tools/pvz2-windows-settings.c` 中有 GENERAL / GAMEPLAY / KEYBOARD / FILES / ABOUT 五页、INI 暂停键配置；0.1.2 发布说明记载默认 Esc、改键、冲突检查、清除与恢复默认。 | 五页独立 Settings.exe 和实际键位、文件管理行为作为最低验收。 |
| LegendEX-Darwin | 中英 README 记录作者、头图、Slim 安装流程、官方 QQ 群或公告、Windows 实跑以及 iOS 真机待测；0.1.2 发布说明写明本次仅更新 Windows，iOS 仍为 0.1.1。 | README 由五问生成，正式发布必须双平台同版并重新构建；真机待测据实标注。 |
| [Thyme-Darwin](https://github.com/BigSmokeGuns/Thyme-Darwin) | 0.2.4 发布说明同样只更新 Windows，iOS 仍为 0.1.0。此前 R37/R38 已约定双平台统一发布。 | 执行新版统一发布规范，以两个附件和相同版本的验收门禁覆盖旧分平台路径。 |
| [Myth-Darwin](https://github.com/BigSmokeGuns/Myth-Darwin) | `docs/reports/f1-guest-map.md` 以 LegendEX 2.2 为参照，恢复目标 75,924 个函数边界，匹配 26,156 对函数，38 个锚点（35 高置信、2 中置信、1 仅代码匹配）。 | 从 APK 二进制出发，用 .eh_frame、字符串/调用图、RTTI、调用点与指令流重定位；记录证据和置信度。 |
| Myth-Darwin | AOT loader 候选包含额外两个模组原生库，运行时驱动明确加载该库；0.1.0 说明记载 Windows 可进入实际关卡、iOS 完成编译，真机安装与运行仍待验证；README 记载原 APK/OBB 足以离线游玩。 | 混合型优先复用静态重链接 + 运行时兼容机制，按实际依赖和钩子机制完成验证。 |

### 10.1 取证规则与不确定项

- Myth 的报告与代码支持从原始 APK+OBB 开展混合型移植。不同引擎世代、架构、资源与原生依赖仍须逐一取证。
- Myth 后续暂停注册表偏移通过目标调用点调整；本次检查未获得该修改后的实机热键验收记录，标记待确认；iOS 真机体验同样待确认。
- LegendEX、Thyme 分平台发布是历史事实。统一发布、三轮计数及等待/挂机协议是本轮用户确认的执行规则。
- 新增的五问、模板、验收及更新 Skill 规则在 `skills/pvz2-android-port/references/USER-REQUIREMENTS.md` 中从 R59 记录。

---

## 11. Windows 植物预览正常但十字标记消失（2026-12-27）

### 11.1 现象与根因

用户提供四款改版的关卡截图：Myth 与 Evolve 的植物预览和行列十字正常；Thyme 与 LegendEX 只有选中植物预览，缺少十字高亮。设置已存在，默认亮度为 45%。两款故障工程的 `husk-tl-pvz2.c` 仍引用旧基座的光标放置检查、服务及应用地址，其中旧分配器入口 `0x531190` 落在目标非代码区。仅检查原有 38 个 `GUEST_` 锚点会漏掉这些额外的裸地址。

### 11.2 目标构建取证示例

以正常工作的 Evolve 为参照，对比 Thyme / LegendEX 库；两后者的 `libPVZ2.so` 仅三个包名后缀字节不同。依据 ARM64 指令流、PLT/GOT 重定位和调用点得到以下实例：

| 用途 | Thyme / LegendEX 地址 | 证据 |
|---|---|---|
| LawnApp 全局 | `0x26e9d00` | Board getter `0xd2c330` 经 GOT `0x26677f8` 重定位到该全局，再读 app+0x9a8；确认候选属于当前 Board。 |
| 放置服务全局 / 初始化 | `0x26c0f60` / `0x9fed74` | 初始化中 ADRP/STR 写入目标全局，归一化指令 26/32 匹配。 |
| 分配器入口 | `0x5699f0` | PLT 经 GOT `0x265ee30` 解析 `_Znwm`。 |
| 放置判定 | `0x9ffb20` | 对应 Evolve `0x9f7fe8`，64/64 归一化指令一致。 |
| 网格检查 | `0x11293c8` | 对应 Evolve `0x1112c7c`，40/40 归一化指令一致。 |

修复使用目标原生地址、验证 LawnApp 候选对应当前 Board，宿主十字绘制逻辑沿用既有实现。以上数值仅适用于验证过的目标库；每个其他构建必须重新核实。详见 [Thyme 14c8a8f](https://github.com/BigSmokeGuns/Thyme-Darwin/commit/14c8a8f) 与 [LegendEX e813b38](https://github.com/BigSmokeGuns/PvZ2LegendEX-Darwin/commit/e813b38) 的 `docs/reports/f1-guest-map.md`。

### 11.3 验收与后续规则

- 新 Windows ZIP 下载后用独立存档副本进入实际关卡；运行日志出现草坪几何 `valid 1`、9×5、`known 1 allowed 1`、`cross 1`，默认亮度 45%，并记录键盘选卡后的原生 pending cursor。
- 用户确认两款运行通过，随后 [Thyme v0.3.1](https://github.com/BigSmokeGuns/Thyme-Darwin/releases/tag/v0.3.1) 与 [LegendEX v0.1.3](https://github.com/BigSmokeGuns/PvZ2LegendEX-Darwin/releases/tag/v0.1.3) 均成为正式 Latest，分别含 Windows ZIP 和 iOS IPA。iOS 真机验收、亮度两端及所有地图的全面测试仍无本次证据。
- 新增 R69：将鼠标与快捷键选卡后的植物指针、行列十字和亮度调节设为所有 Windows 移植的实际关卡验收项；依次检查选中状态、几何、原生放置判定和宿主绘制。即使没有 `GUEST_` 前缀也检查目标地址。已正常改版不重复升版，修复版按 R64 双平台同版发布。
