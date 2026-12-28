# 用户要求总表（历次移植与用户确认）

> 来源：Thyme-Darwin 移植全过程中用户提出的全部要求、纠正与 bug 反馈（2026-12-14 ~ 2026-12-18，含后续版本 0.2.0–0.2.3 的迭代）。
> 本表是「需求层」：用户要什么、怎样算做到、在 Thyme 里落在哪、移植其他改版时怎么照用。
> 方法层见同仓库 `docs/DEVELOPMENT-EXPERIENCE.md` 与 `../SKILL.md`。
>
> 每条格式：**编号 · 用户要求（原意）** → 验收标准；「Thyme 落点」是可查证的实现事实。
> 编号 `R01–R69` 按历史顺序追加，旧编号保持不变；移植其他改版时按第九节「可复用验收清单」逐条对齐。

---

## 一、路线与边界（最早确立，全程不变）

| 编号 | 用户要求 | 验收标准 | Thyme 落点 |
|---|---|---|---|
| R01 | **目标平台：iOS 优先，Windows 后置**；设备未越狱、有自有证书可签名安装 IPA | iOS 15.5+ 免越狱免 JIT 的 `.ipa`；Windows 免模拟器 x64 可玩 | ADR-0002：自带宿主 + ELF→Mach-O 静态重链接；ScarletNX 首启重编译（Windows x64） |
| R02 | **不重写引擎、不做资源转码**；只做移植所需的最小改动 | 游戏逻辑/玩法零改动；OBB 内 RSB/RTON/PTX/PAK 原样由引擎读 | `aot-convert.py` 只转 `.so`；OBB 不转码直接投递 |
| R03 | **公开仓库与产物不得含游戏解包文件、不得有破解/游戏文件直链** | 仓库无 `apk/obb/ipa/pak/ptx/rton/pam` 等；README/文档无游戏文件下载直链；产物默认不含游戏 | `scripts/check-repo.sh` 门禁（禁解包产物 + 禁直链）；CI 从草稿 release `build-inputs` 读后即弃 |
| R04 | 交付形态允许「玩家自带 APK/OBB」（见 R32） | 发布包不含 EA 原始资源；玩家用自己合法副本导入 | slim `.ipa`（约 20–60 MB）+ Windows 便携 zip（不含 APK/OBB，放 `Game/`） |
| R05 | 许可证守住上游：本项目派生自 GPL-2.0 的 Reflourished-Darwin | 仓库与分发产物 GPL-2.0 并附源码；不引入 AGPL 代码 | 仓库 LICENSE=GPL-2.0；无 AGPL 代码（格式文档参考、实现自写） |
| R06 | 补丁只用**静态、可 diff、可回退**的方式；禁止注入 dylib | Mach-O 改动全由 LIEF 等脚本生成，可重跑比对 | `aot-convert.py`、`aot-hooks.py`（表为空） |
| R07 | 工具链**幂等**：任何转换步骤重跑结果相同 | 重跑产物一致、可对比、可回退 | 转换器与构建脚本设计；`check-build.py` 自检 |
| R08 | 本机是 Windows、无 Xcode/MSVC：构建全走 GitHub Actions，本地只做静态分析/Python 工具/改动 | 本地不试图 `build.sh`；所有产物来自 CI（macOS runner 出 IPA，ubuntu + llvm-mingw 交叉出 Windows） | `.github/workflows/thyme.yml`、`windows-thyme.yml`、`publish-ios.yml` |
| R09 | 仅个人研究自用，不分发含 EA 原始资源的包体 | 同 R03/R04 | 发布页声明；OBB 永不入库 |

---

## 二、命名、品牌与图标

| 编号 | 用户要求 | 验收标准 | Thyme 落点 |
|---|---|---|---|
| R10 | **全局改名规则（用户两轮澄清后定稿）**：把 `Reflourished` 换成 `Thyme`——前面有空格就留空格，没空格就不加；`rfl` 简写换 `thy` | 显示名带空格、类名/互斥量无空格、文件名连字符、包名与 OBB 名用改版本名 | 显示名 `PvZ2 Thyme`；类名/互斥量 `PvZ2Thyme`；exe `PvZ2 Thyme.exe`；设置程序 `PvZ2 Thyme Settings.exe`；`PvZ2-Thyme-1.0.thy-<ver>-<平台>.zip/.ipa`；包名 `com.ea.game.pvz2_thy`；OBB `main.713.com.ea.game.pvz2_thy.obb`；bundle id `io.github.bigsmokeguns.thyme`；更新源指向本仓库 |
| R11 | 改版没有名字的地方沿用上游名会失真：**描述上游真实机制的技术注释保留原库名** | 注释里 `libRFLib.so` 等真实库名不改 | `husk-tl-pvz2.c` 中描述 Reflourished 的 `libRFLib.so` / 452 钩子的技术注释保留 |
| R12 | **图标用改版自己的图标** `PVZ_Thyme.png`（1024×1024）；标题栏、任务栏、快捷方式、设置程序、发布页都用它 | exe 与设置程序嵌入改版图标；窗口类 `hIcon` 指向资源 1；发布页图片/图标一致 | `PVZ_Thyme.png` → `pvz2.ico`（7 尺寸 16/24/32/48/64/128/256）；`class_icons()` 给所有窗口类挂图标；`build-ios-ipa.sh` 图标兜底 `docs/banner/icon.png` |
| R13 | **「回退到 0.1.0」是对的名称/范围，不是退回原始代码**（用户原话点名 0.1.0 + 名字 PvZ2Thyme + PVZ_Thyme 图标，经澄清） | 名称/图标/版本号回到 0.1.0 语义，但 Thyme 启动适配（bionic/JNI/OBB/包名）保留；Windows 仍 x64 可玩；「排除」的新功能以 release notes 明示 | 分支 `thyme-0.1.0` 基于 0.1.0 重放适配；`release-notes/0.1.0.md` 明列排除的静音/崩溃/锯齿/F11 四项 |
| R14 | 旧名字不能留在任何「机器看得见」的地方 | 全局扫描 `pvz2_rfl` 等只在历史说明注释里出现；实际宏 `PVZ2_PKG` 等已是新值 | 包名脚本、`smoke-test.ps1` 通配符、`data/game-*.json`、`pvz2-game.h` 同源 |

---

## 三、Windows 版运行体验

| 编号 | 用户要求 | 验收标准 | Thyme 落点 |
|---|---|---|---|
| R15 | **窗口大小可控制**：用户抱怨「画面拉伸糊」后提出设置项；窗口可固定为指定像素（预设/自定义/可调），画面一一对应、不拉伸变形 | 设置改窗口大小立即生效；F11 全屏后实际 surface 跟着变、非拉伸 | 设置「常规→窗口」预设/自定义（`live` 应用）；超采样改为连续比例 |
| R16 | **画质/锯齿修复**：Windows 画面不能拉伸糊、不能有锯齿；设置里可调「抗锯齿强度」 | 画面按像素映射、非整数拉伸消除；抗锯齿强度可选（自动/关闭/125%–300%）；改后立即生效 | `husk-tl-egl.c` pbuffer + 16-tap GPU box 降采样；`[display] renderScale` / `TL_PVZ2_RENDER_SCALE`；自动按 4.2MP 预算 |
| R17 | **快捷键全部可用、可自定义、有提示**：种子包 `1 2 3 4 Q W E R 5 T`、铲子 `S`、快进 `Tab`、植物食物 `F`、强化 `Z X C`、收集阳光 `Space`、`F11` 全屏、`Ctrl+,` 设置；每个键可改、冲突只归一个键；关卡中控件角落显示按键 | 实际按键逐项可用；自定义并写入 settings.ini；控件角落标出按键（游戏自带字体）；「在关卡中显示按键」默认开启 | 修 Thyme 暂停注册表偏移 `board+0x6d0`（旧 0x6c8 导致偶发全失效）；RTTI 法重找 vtable 白名单；键盘页改键 + 按下/松开选项 |
| R18 | **黑屏是阻断级 bug**：用户报「有声音可交互但全屏黑」（0.2.1） | 修复后实机画面非黑、非花屏；冒烟有像素证据或人工截图 | 0.2.2 修复（d182f21）：`q_present` 拷贝前按渲染尺寸 `glTexImage2D` 分配存储（原先只有 `glGenTextures`，拷贝是 INVALID_OPERATION 空操作） |
| R19 | **全中文化**：Windows 软件界面、README、GitHub 发布页都要中文 | 设置程序全部字符串中文；README 有 `README.zh-CN.md`；release notes 与旧版本页已中文化 | 29 处窗口文本中文化；`release-notes/*.md` 中文；`release-notes.py` 中文输出；发布页 `gh release edit --notes-file` 重写 |
| R20 | **移除 Discord 集成**（0.2.1） | 不再有 Discord 按钮/字段/INI 项/配置 | UI/ini/struct/调用/sources 全删，两个 `.c` 不再编译 |
| R21 | **存档留在便携目录 `data\`**；更新不丢存档 | 玩家数据不随 zip 覆盖；`data\` 保留即保留存档 | `data/` 与 exe 同级；`win-settings-tool.c` 便携判定（`data\` 存在或 `TL_DATA`） |
| R22 | **图标必须全对**（标题栏/任务栏/快捷方式/旧快捷方式） | exe 与设置工具图标是改版图标；窗口类 icon 正确；旧快捷方式如指向旧目录需提示用户 | `class_icons()`；向用户说明 `E:\desktop\PvZ2 Reflourished.lnk` 指向旧安装（图标缓存） |
| R23 | Windows 是 **x64 便携 zip**；首次启动翻译游戏代码（可接受等待），以后直接打开 | 首启显示准备进度/等待提示，二启秒开；30 分钟稳定；无未解析导入 | ScarletNX 首启重编译 + bionic 兼容函数 + 签名表；`pvz2-windows.c`；`package-thyme.sh` |

---

## 四、Windows 设置小程序 `PvZ2 Thyme Settings.exe`

> 用户原话起点：「建议加一个设置小程序」（12-14 22:50）；后要求「把『关于』页面里的『文件』模块独立成与『常规』『游戏』『键盘』同一等级的页面」（12-18，0.2.3）。

| 编号 | 用户要求 | 验收标准 | Thyme 落点 |
|---|---|---|---|
| R24 | 提供独立的 `PvZ2 Thyme Settings.exe`，不启动游戏也能改设置 | exe 与游戏同目录；可双击直接打开；设置写入 `settings.ini`，游戏与设置共用同一份 | `win-settings-tool.c` 入口 + `pvz2-windows-settings.c` 界面；`build-x64.sh settings-tool`；zip 打包 |
| R25 | **页面结构**：与「常规」「游戏」「键盘」同一等级的独立页面。最终 5 页：常规 / 游戏 / 键盘 / 文件 / 关于 | Tab 顺序与命名完全一致；「关于」页不再有原文件模块，只留一行指向「文件」 | `pvz2-windows-settings.c`：`GENERAL, GAMEPLAY, KEYBOARD, FILES, ABOUT`；`fill_paths` 只填 FILES |
| R26 | **文件 → 存档**：① 显示存档文件夹地址 `…\data\sdcard\Android\data\com.ea.game.pvz2_thy\files\No_Backup`；② 可在这里打开存档文件夹；③ 支持导入 `pp.dat`（用户选择后粘贴到上述目录）；④ 若该路径已有 `pp.dat`，**弹窗询问是否覆盖**（必须警告「可能导致原存档丢失！」）；⑤ 支持导出该目录的 `pp.dat` | 地址文本完整可读、与游戏实际读写目录一致（便携=data，安装=`%APPDATA%\PvZ2 Thyme`）；打开文件夹可用；导入：已有存档时弹窗默认「否」，选否不写任何东西，选是才覆盖并提示重启生效；导出：保存对话框默认 `pp.dat`，拒绝导出到自身；提示操作前先退出游戏 | `ID_OPEN_SAVES / ID_IMPORT_SAVE / ID_EXPORT_SAVE`；`MessageBoxW(... MB_YESNO|MB_ICONWARNING|MB_DEFBUTTON2, "覆盖原存档")`；`win-settings-tool.c` 把 `saves_dir`（saves root）与 `data_dir`（`%LOCALAPPDATA%\PvZ2 Thyme`）分开解析 |
| R27 | **文件 → 导入游戏文件**：用户分别选择 Thyme 版 APK 和 OBB；**用户提交的文件名可能不同，程序默默改名**后放入 `…\Game`；该目录文件名严格为 `pvz2.apk` 与 `main.713.com.ea.game.pvz2_thy.obb`；不改用户的源文件 | 任选文件名（如 `xxx (1).apk`）导入后 `Game\pvz2.apk` 与 `Game\main.713.com.ea.game.pvz2_thy.obb` 存在且内容与源一致；导入对话框提示改名结果；页面显示「已导入（x.x MB）/未导入」及 Game 文件夹位置并可打开；选到已是目标文件时不重复复制；空文件/不存在给出错误提示 | `ID_IMPORT_APK / ID_IMPORT_OBB / ID_OPEN_GAME`；`g_game_dir_w = exe目录\Game`；`import_game_file()` 复制到 `target = pvz2.apk | main.713.com.ea.game.pvz2_thy.obb` |
| R28 | **文件 → 游戏数据与日志**：保留打开 data 文件夹（含 `pvz2.log`）的入口；发布页/README 的日志路径指向「文件」页 | 按钮可打开含 `pvz2.log` 的 data 目录；`release-notes/footer.md` 描述正确 | `ID_OPEN_DATA` → `g_host.data_dir`；footer 改为「Windows：设置 → 文件 → 游戏数据与日志」 |
| R29 | 设置项覆盖用户抱怨过的点：窗口大小、抗锯齿强度、「在关卡中显示按键」、种子包按下/松开种植、窗口/退出行为、键盘改键、更新检查（有则显示） | 设置工具内可改并即时/重启生效；与游戏行为一致 | 常规组：窗口/画质/退出；游戏组：显示按键/种植方式；键盘页；关于页的更新组（`pvz2_updates_configured()` 为空则隐藏） |
| R30 | 设置程序也要**全中文 + 改版图标 + DPI/深色适配** | 所有标签/弹窗/按钮中文；窗口类图标为改版图标；高 DPI 布局不乱；标签无灰色底 | `WM_CTLCOLORSTATIC` 自绘；`S(x)` DPI 缩放；`class_icons()`；`pvz2-windows-darkmode.h` |
| R31 | **做完后更新 GitHub 页面和发布版**（0.2.3 原话） | 功能落地 → README（中英）说明写入 → VERSION + release-notes → CI 发布 → 发布页资产齐全且最新 | 见第六章；0.2.3 已按此走完 |

---

## 五、iOS 版形态

| 编号 | 用户要求 | 验收标准 | Thyme 落点 |
|---|---|---|---|
| R32 | **不能「装了 ipa 就自带游戏直接玩」；要「先装 ipa → 再导入自己的 APK + OBB」才能玩，与 Windows 一致** | IPA 不含 APK/OBB（纯壳）；首启引导用系统文件选择器依次选 APK → OBB；导入后启动 | `PVZ2GameImporter`（UIDocumentPickerDelegate）；`build.sh --slim` 语义扩为连 APK 也不打包（`IOS_APK=""`）；`build-ios-app.sh` 跳过游戏文件 |
| R33 | **严格校验**：选错文件要拒绝，不能崩溃或静默错误 | 导入时对照构建期 SHA-256（APK 整体、OBB 整体）校验；不符拒绝并提示；通过后启动 | `pvz2-game.h` 新增 `PVZ2_APK_SIZE / PVZ2_APK_SHA256`（`gen-game-header.py` 从 game json 生成） |
| R34 | 也支持用「文件」App / Finder 手动放文件 | `UIFileSharingEnabled` 开启；`Documents/pvz2.apk` 与 `Documents/obb/main.713.com.ea.game.pvz2_thy.obb` 路径生效 | `pvz2-ios.m` `find_inputs()` |
| R35 | **iOS 崩溃要能自证**（用户报闪退但找不到日志/报告） | `Documents/pvz2.log` 记录 pc/lr 解析成「库名+偏移」+ 10 帧调用栈 + 线程名；崩溃信号交还系统以产出 `.ips`（不许 `_exit` 吞掉） | `on_crash`：`signal(sig, SIG_DFL); raise(sig);`；日志路径与抓取方式写入 `docs/ios-first-run.md` |
| R36 | 签名方式兼容主流侧载：SideStore / AltStore / Sideloadly / LiveContainer 或自有证书 | 未签名 IPA 可由以上工具用用户证书重签安装；iOS 15.5+ | README「在 iPhone / iPad 上安装」步骤 |

---

## 六、发布与版本工程

| 编号 | 用户要求 | 验收标准 | Thyme 落点 |
|---|---|---|---|
| R37 | **一个版本一条 release**：不再按平台分开发布；Windows zip 与 iOS ipa 放在同一 tag 下 | 同 tag `v<app版本>` 同时含 zip+ipa；先到者建 **draft**，最后到者才 `--draft=false`；旧的 `windows-v*` / `ios-v*` release 与 tag 删除 | `scripts/publish-release.sh` + `scripts/publish-ios.yml`（`publish-when-ready.py` 守望） |
| R38 | **版本号必须自洽**：VERSION == 产物版本 == tag == 发布页 | `VERSION` 递增（0.1.0 → 0.2.3）；ipa 的 `CFBundleShortVersionString` 与 checkout `VERSION` 一致；iOS 代码没改也要为对齐版本重编一次 | `scripts/ipa-version.py`；`VERSION`；tag `v$APP_VERSION` |
| R39 | **文件名以平台结尾**，版本含在名字里 | `PvZ2-Thyme-1.0.thy-<ver>-Windows-x64.zip` / `PvZ2-Thyme-1.0.thy-<ver>-iOS.ipa` | `package-thyme.sh`、`build.sh`；`release-notes.py` 靠后缀认平台 |
| R40 | **发布页中文**：更新点（玩家向）、全部改动、下载表（从实际附件读回）、安装说明、反馈与日志位置 | 页面全中文；旧版本页也重写中文；footer 的日志路径正确（Windows = 设置→文件） | `release-notes/<ver>.md` + `release-notes/footer.md` + `release-notes.py`；`gh release edit --notes-file` |
| R41 | **每次功能/修复完成 = 更新 GitHub 页面 + 发布版**（0.2.3 原话） | 提交推送 fork → 升 VERSION + 新 release-notes → 触发 CI → 发布成功 → 资源可下载且是最新 | 0.2.0/0.2.1/0.2.2/0.2.3 均按此闭环 |
| R42 | **发布前真实可见的验证**：不能只看 CI 全绿（黑屏曾从 CI 漏过） | CI 冒烟 + 本机实跑/截图（非黑、非花屏、帧率正常）+ 真机人工比对 | `work/shot-022.py` 截屏；CI windows-2025 冒烟截图；本机 60 fps 实测 |
| R43 | 发布后同步本机运行目录与桌面解压目录（保留 `data/`，旧 exe 备份） | `out/` 与桌面目录 exe 为新版；玩家数据不丢 | `work/backup-desktop-<ver>`；覆盖 zip 解压 |
| R44 | 更新机制存在时别丢设置/存档：更新前询问、每天查一次、存档设置不变 | 「关于」页更新组可用（有配置时）；自动检查开关写入 settings.ini | `pvz2-windows-updates.*`；`pvz2-updates_configured()` |

---

## 七、README、安装教程与文档

| 编号 | 用户要求 | 验收标准 | Thyme 落点 |
|---|---|---|---|
| R45 | **两个 README（英文 `README.md` + 中文 `README.zh-CN.md`）同步维护**，可切换 | 两份内容语义一致；顶部互链；改了一份必须改另一份 | `README.md` ↔ `README.zh-CN.md` 顶部 `<a href>` 切换 |
| R46 | **README 里必须有「怎么安装游戏」的教程**，且教程要写明「去官方 QQ 群或者 Discord 下载游戏文件」 | 三步：① 官方渠道获取 APK+OBB（QQ 群 / Discord）；② Windows 安装；③ iPhone/iPad 安装。含所需两个文件的体积/文件名要求/对应版本，及默认按键、存档位置 | `README*.md`「安装游戏 / Installing the game」：官方 QQ 群 + [PvZ2: Thyme Official Server](https://discord.gg/3ZQkWzqVU3)；Windows（zip → `Game/` 或 Settings 导入 → 运行 → 首启等待 → 按键 → 存档）；iOS（ipa → 侧载 → 首启导入） |
| R47 | **不编造不可核实的信息**；拿不到公开事实时给出官方可查渠道 | QQ 群号查不到就写「群号或加群入口以作者某个Tony 的 B 站主页/官方公告为准」；Discord 链接必须实际可验证 | README 的 QQ 群描述指向 `space.bilibili.com/164579608`；Discord 邀请经官方 API 核实 |
| R48 | README 的 Status/限制段反映**真实状态**，不写过期声明 | 「能玩/在测/未测」与实际一致；不含上游 Reflourished 的过期说明 | `README*.md` Status 表与 Limits |
| R49 | 同步更新项目内说明：`runtime/win/README.md`、`docs/windows-shipping.md`、发布页 footer | 描述与设置程序/产物一致 | 0.2.3 的 `runtime/win/README.md` 五页与 Files 段；footer 日志路径 |
| R50 | 沉淀可复用知识：方法论 Playbook + 提示词手册 + Skill（本仓库） | 每次大改版/大修复后把「停在哪/根因/通用教训」入表 | `docs/PORTING-PLAYBOOK.md`、`docs/PORTING-PROMPT-PLAYBOOK.md`、本 Skill 与 `USER-REQUIREMENTS.md` |
| R51 | 改名/改文案不得留下机器可见的旧标识（旧包名、旧通配符、旧图标缓存问题） | `rg` 全局搜索旧名仅出现在历史说明注释中；脚本通配符匹配实际文件名 | 0.1.0 回退时的 `pvz2_rfl`、`smoke-test.ps1 -Filter` 教训 |

---

## 八、协作方式（用户对 Agent 的过程要求）

| 编号 | 用户要求 | 验收标准 | Thyme 落点 |
|---|---|---|---|
| R52 | 用户报 bug → 先定位根因再修，不接受「碰巧好了」 | 有日志/代码/反汇编证据链；修完给验证 | 快捷键偶发失效 → 暂停偏移 +0x6d0；黑屏 → 纹理未分配存储；iOS 闪退 → 崩溃路径 `_exit` |
| R53 | 有分叉/不确定时**先问用户**再动手（AskUserQuestion） | 问题具体、选项明确；用户选择后按选择执行并留痕 | 回退范围（真回退 vs 只改名）、iOS 导入方式（应用内引导）、发布节奏（先改需求） |
| R54 | 用**真实工具与真实界面**验证，不靠推断 | 本地 mingw 编译 + UI 自动化端到端（导入改名/覆盖确认「否」「是」/导出）；CI 真实 runner；发布后下载 zip 实跑 | `work/test-files-e2e.py`、`shot-files.py`、`shot-022.py` |
| R55 | 用户要求「停掉构建」等操作指令立即执行，并说明影响 | 在途/队列运行处理干净；不误伤必要产物 | 曾 `gh run cancel` 停掉全部构建；旧分平台 release 删除 |
| R56 | 保持 Git/仓库卫生：不提交游戏文件、CRLF 不混入、提交规范（`feat/fix/chore/docs` + scope）、推送到 fork 分支 | `git status` 干净；提交前 `tr -d '\r'` + `-c core.autocrlf=false`；`check-repo.sh` 通过 | 提交 `f5354bd`/`d7b730c`/`6cf933e`/`2186fd8` 等；微软 CRLF 坑已记录 |
| R57 | 重要节点写工作日志，便于下轮接续 | `.workbuddy/memory/YYYY-MM-DD.md` 记录完成项、证据、待办 | 2026-12-14 / 12-16 / 12-18 日志 |
| R58 | 本表本身：**把整个 Thyme 全程我对你的要求总结出来，写进 PvZ2-mod-Tunnel 的 skills，供移植其他改版复用** | 本文件 + SKILL.md「用户要求基线」+ README 索引 | `skills/pvz2-android-port/references/USER-REQUIREMENTS.md` |

---

## 九、可复用验收清单（换改版时逐条过）

> 把 `<...>` 换成目标改版的事实（包名、图标、基座版本、官方社区渠道）。

**路线与合规**
- [ ] 目标平台、最低系统、签名方式已确认（R01）
- [ ] 未改引擎逻辑/未转码资源（R02）
- [ ] `check-repo.sh` 类门禁通过：无解包产物、无游戏直链（R03）
- [ ] 许可证与上游一致（GPL-2.0 + 源码），无 AGPL（R05）
- [ ] 补丁静态可 diff、工具幂等、构建全在 CI（R06–R08）

**命名 / 品牌**
- [ ] 改名规则按改版名重套（空格/简写/包名/OBB 名/bundle id）（R10）
- [ ] 图标套改版图标；exe、设置程序、标题栏、任务栏、发布页一致（R12）
- [ ] 全局搜索无旧包名残留（R14/R51）

**Windows**
- [ ] 窗口大小可锁、画面不拉伸（R15）
- [ ] 抗锯齿强度可调且生效（R16）
- [ ] 快捷键逐项可用、可自定义、关卡内显示按键（R17）
- [ ] 快捷键、单击卡槽两种选卡路径均在合法草坪格显示正确植物预览及行列十字；亮度默认 45%、可调并持久化，非法格和取消时正确隐藏，实测截图与日志（R69）。
- [ ] 全屏/缩放后无黑屏（纹理存储检查）（R18）
- [ ] 界面/发布页/README 中文（R19）
- [ ] 存档在 `data\`，更新不丢（R21）

**设置工具**
- [ ] 5 页同级：常规 / 游戏 / 键盘 / 文件 / 关于（R25）
- [ ] 文件→存档：显示路径、打开、导入（覆盖弹窗默认否+丢失警告）、导出（R26）
- [ ] 文件→导入游戏文件：任选文件名→自动改名为 `pvz2.apk` 与 `main.713.<pkg>.obb` 进 `Game/`，显示状态（R27）
- [ ] 文件→游戏数据与日志入口可用（R28）
- [ ] 弹窗/按钮/标签全中文、DPI 正常、改版图标（R30）

**iOS**
- [ ] ipa 不含 APK/OBB；首启引导导入；SHA-256 严格校验（R32/R33）
- [ ] 文件 App 手动路径可用（R34）
- [ ] 崩溃日志 + 系统 `.ips`（崩溃交还系统）（R35）

**发布**
- [ ] 一个版本一条 release，双平台同 tag，draft→public（R37）
- [ ] VERSION == ipa 版本 == tag；文件后缀以平台结尾（R38/R39）
- [ ] 发布页中文（更新点/全部改动/下载表/日志路径/反馈）（R40）
- [ ] CI 绿 + 真机截图人工确认（R42）
- [ ] 发布后同步本机/桌面目录并保留 `data/`（R43）

**文档**
- [ ] 中英 README 同步、顶部互链（R45）
- [ ] 「安装游戏」教程：官方 QQ 群 / Discord 下载文件 → 平台步骤 → 文件名/版本 → 按键/存档（R46）
- [ ] 不可核实信息不编造，给官方渠道（R47）
- [ ] 项目内文档（win README、shipping、footer）同步（R49）

---

## 十、来源与边界（R01–R58 历史记录）

- 本表整理自 Thyme-Darwin 会话记录与工作日志：`.workbuddy/memory/2026-12-14.md`、`2026-12-16.md`、`2026-12-18.md`，以及 `vendor/rfd`（BigSmokeGuns/Thyme-Darwin）提交历史与 release 页。
- 只记录**用户明确提出的要求**；由 Agent 自行提出的实现手段/辅助决策（如具体脚本名、工具选型）不在此表，见 `docs/DEVELOPMENT-EXPERIENCE.md` 与 `../SKILL.md`。
- 个别原话无法逐字复原处按语义转述（如「回退到 0.1.0」「设置程序全中文」「去官方 QQ 群或者 Discord 下载游戏文件」为原话要点）。
- 本仓库仍然**不含任何移植代码与游戏资源**；所有文件路径/命令仅为经验引用。

---

## 十一、后续新增通用要求（R59–R69）

R59–R68 来源：用户提出 PvZ2-mod-Tunnel 双 Skill 优化任务，并确认七项默认决策。R69 来源：2026-12-27 用户提出并验收四款改版指针与十字标记修复。下表为当前规范；历史项目落点只用于追溯，不代表所有项目均已实现。本轮新增规范的实施对象为后续移植和更新任务。

| 编号 | 用户要求与确认的默认方案 | 验收标准 | 依据或状态 |
|---|---|---|---|
| R59 | 开工前逐条五问，作者/官方社区/平台/头图/GitHub 仓库，Q5 条件追问创建与可见性或已有链接。 | 五问及条件追问全部回答再开工；S0–S6 映射一致；官方渠道不能核实则指向可靠作者公告或待确认。 | 本轮新增；R46/R47/R53 扩展。 |
| R60 | 正式发布默认 Slim，原 Full/Slim 前置问题由该规则取代；用户明确要求且具备权限时可自用 Full。 | 正式 zip/ipa 无 APK/OBB，导入用户自有正版游戏副本；本地 Full 例外有记录。 | R03/R04/R32 延伸。 |
| R61 | 默认双平台、iOS 优先，单平台可开发和测试；不创建仓库则本地交付。 | 用户确认平台及仓库；正式发布始终双平台。 | R01 扩展，本轮确认。 |
| R62 | APK+OBB 改版（含混合型）优先沿用 Myth 静态重链接与驱动锚点重定位路线，无需原始源码或现成地址库作为前置条件。 | 提取完整库清单，证据化重定位、验证钩子及依赖、逐平台真实运行；阻塞时报告证据。 | Myth 的 F1/F2 报告和 Windows 启动记录；通用兼容性待逐个验证。 |
| R63 | Actions 固定重试协议，5 次失败后确认等 10 分钟，第二轮 5 次后等待 30 分钟，第三轮 5 次后停止报告；明确挂机后每轮 5 次、间隔 10 分钟直到成功。 | 区分代码报错和基础设施取消并计数；完整 run/attempt、链接、时间和日志尾部；每轮报告挂机状态。 | 本轮新增；恢复 R52/R55 证据及停止指令。 |
| R64 | 任一平台更新必须统一升版、重新构建 Windows 与 iOS，恰好两个正式附件同一 tag；废弃平台独立版本规则。 | 同提交、版本、tag、包内版本一致；两包通过验收后公开；源代码自动附件除外。 | R37/R38 强化；覆盖 LegendEX 0.1.2、Thyme 0.2.4 实际分平台发布策略。 |
| R65 | 中英 README 完整安装教程、真实状态、头图与署名；Release 下载表列出两个实际附件的文件名、大小和链接。 | 两种语言互链、渠道与 APK/OBB 版本文件名/体积、平台安装步骤、默认按键、存档及发布资产实际信息正确。 | R40/R45–R49 扩展。 |
| R66 | Windows 成果至少匹配 LegendEX 设置工具五页结构及行为，包括可配置暂停键。 | 独立 Settings.exe；五页、画质、键位、存档导入导出及覆盖保护、游戏文件导入、日志路径逐项实际验证。 | LegendEX 功能形态；R17/R24–R30 强化。 |
| R67 | 新建 PvZ2-Tunnel-Update，以原对话已实现并获用户验收的新需求驱动回写。 | 自动或手动触发；需求证据完整；七类归档；冲突经确认；更新 Skill 版本、变更记录、顺延需求编号及模板；输出可 diff 清单。 | 本轮新增，延伸 R50/R58。 |
| R68 | 默认仅修改 Skill 和文档，通用文件语义不得变化；Skill 自身采用 SemVer；本地生成 diff，经用户确认再提交/推送。 | 两个 Skill 最新版本、历史编号及规则可追溯，文档及模板一致；未经授权不改远端。 | 本轮新增。 |
| R69 | 所有移植改版的 Windows 端都必须正常支持「指针显示选中植物」和「十字标记亮度」：快捷键或单击卡槽后，移入草坪同时显示选中植物与十字。不能可靠修复时重新移植，所有需要更新的项目发布新版本。 | 游戏页默认启用、亮度默认 45% 且可调 0–100%；分别实测鼠标和快捷键、合法/非法格、取消选择、亮度变化、保存重启及实际截图/日志。目标库的全部光标相关地址取证；修复版按 R64 双平台同版发布。 | 2026-12-27，Myth/Evolve 用户截图正常；Thyme v0.3.1（14c8a8f）和 LegendEX v0.1.3（e813b38）修正光标地址；实际关卡日志出现 `valid 1`、`known 1 allowed 1`、`cross 1`，用户确认运行通过后设为 Latest。详见开发经验 §11。 |

### 当前适用关系

- R59、R60 替代旧 Skill 的开工前三问及 Full/Slim 问题，原要求编号保留为历史依据。
- R61、R64 明确单平台开发与正式双平台发布之间的关系，覆盖旧独立平台版本与单附件发布做法；R37、R38、R41 已有的同版发布要求继续有效。
- R69 扩展 R17/R66 的 Windows 关卡与设置验收，并适用 R52/R54 的真实取证和 R64 的统一发布。
- R65 扩展 R45–R49，R66 扩展 R17/R24–R30。R20 的 Discord 集成移除仅指游戏/设置内集成，官方社群入口可在 README 中使用。
- 后续由更新 Skill 检索本总表最大编号，从 R70 追加；疑似重复需求引用已有编号，用户确认替换或合并时记录影响的旧编号、条款与新适用关系。

### 新增复用验收

- [ ] 五问完成，Q5 分支已确认，正式 Slim（R59–R61）。
- [ ] 混合型锚点、原生库、加载/钩子证据及真实运行（R62）。
- [ ] CI 失败记录和重试时序符合协议（R63）。
- [ ] 同版本双平台新构建、恰好两个正式附件、真实下载表及双语安装（R64/R65）。
- [ ] Settings 五页、快捷键、文件管理逐项验证（R66）。
- [ ] 用户验收后沉淀，要求编号/版本/模板同步，局部 diff 可审阅（R67/R68）。
- [ ] 植物指针、行列十字亮度、鼠标/快捷键、原生放置判定及真实关卡证据齐全（R69）。
