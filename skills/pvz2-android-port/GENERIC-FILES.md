# 通用文件清单（与具体 mod 无关，可提前放入任何改版移植项目）

依据：对 Thyme-Darwin / MYTH-Darwin 两个移植工程逐文件比对——**约 75% 的文件不含任何改版名**，
它们是与具体 mod 无关的通用基础设施。新改版开工时，先把这些一并拷入（或用模板新建），
再只改「改版配置」几个文件（见文末「改版特定文件」）。

## 一、完全通用、逐文件复用（不要改内容）

### converter/（ELF → Mach-O 静态重链接，11 个文件）
- `aot-convert.py`、`aotlib.py`、`aot-hooks.py`、`aot-hook-sites.py`、`aot-mkshim.py`
- `bionic-shim.c`（guest 绑定的 bionic shim；**新 mod 缺的 `_chk` 函数在这里补**）
- `build-shim.sh`、`check-build.py`、`hook-layout.h`
- `build-ios-dylibs.sh`、`build-macos-dylibs.sh`（库列表默认读 `data/game-*.json` 的 `libs`）

### runtime/（运行时与宿主，绝大多数文件通用）
- `runtime/src/translation-layer-next/*`（loader、bionic libc、JNI 无 Java VM、AOT loader 等；
  **只有 `husk-tl-pvz2.c` 的驱动锚点与库列表是改版特定**）
- `runtime/src/translation-layer/*`
- `runtime/tools/pvz2-ios.m`、`pvz2-macos.m`、`pvz2-windows.c`（宿主；改动仅限显示名/包名占位）
- `runtime/tools/*.h`、`*.c`（光标、键位、通知、打开 URL、Discord 等）
- `runtime/win/*.c|.h`、`runtime/win/x64/*`、`runtime/win/installer/*`、`runtime/win/smoke-test.ps1`
- `runtime/tools/regress/build-ios-app.sh`、`build-ios-ipa.sh`、`build-macos-app.sh`（构建宿主）
- `runtime/tools/fonts/level-ui.ttf`（字体）

### scripts/（构建/发布/校验基础设施，32 个）
- `check-repo.sh`（合规门禁）、`app-version.sh`、`gen-game-header.py`（**参数化入口**）
- `fetch-inputs.py`（从 `build-inputs` 草稿 release 取 APK/OBB）、`fetch.sh`、`fetch-angle-macos.sh`、`fetch-sparkle.sh`
- `app-icon.sh`、`make-dmg.sh`、`dmg/*`、`ipa-version.py`、`mod-lib.py`
- `package-release.sh`、`publish-release.sh`、`publish-when-ready.py`、`publish-windows-setup.sh`
- `update-appcast.py`、`update-windows-appcast.py`、`update-altstore-source.py`
- `release-notes.py`、`check-promote.sh`、`check-publish.sh`、`notify-site.sh`、`watch-game.py`、`test-*.py`、`test-run.sh`
- （新增改版若需专用数据同步脚本，放这里，如 `sync-<mod>-data.py`）

### docs/（架构与流程文档）
- `ARCHITECTURE.md`、`GAME-NOTES.md`、`NEW-GAME-VERSION.md`、`TESTING.md`、`RELEASING.md`、`windows-shipping.md` 等

### 根文件
- `build.sh`（构建主入口）、`.gitignore`、`LICENSE`（许可证取决于上游）
- `.github/workflows/` 的骨架（`check.yml`、`angle-windows.yml` 完全通用；`<mod>.yml`/`windows-<mod>.yml` 改名）
- `README.md` / `README.zh-CN.md`（用模板生成）
- `runtime/tools/pvz2-game.h` 是**生成物**（`gen-game-header.py`），不是手改的

## 二、改版特定文件（新改版只改这几处）

| 文件 | 改版相关的内容 | 来源 |
|---|---|---|
| `data/game-<版本>.json` | 包名/OBB 名/版本/哈希/库列表 | S0 采集 |
| `data/hooks-<版本>.json` | 钩子表（补丁型为空） | S0 模组形态 |
| `runtime/tools/pvz2-game.h` | 生成物（不手改） | `gen-game-header.py` |
| `VERSION` | 移植 app 版本 | S0 |
| `release-notes/<版本>.md` | 面向玩家的说明 | S4 |
| `README*`、`altstore/source.json` | 名称/作者/仓库链接 | S4 模板生成 |
| `.github/workflows/<mod>.yml`、`windows-<mod>.yml` | 文件名与少量命名 | S5 |
| `husk-tl-pvz2.c` 的驱动锚点、`candidates[]` | 地址表 + 新增库（混合型）；含无 `GUEST_` 前缀的光标原生地址、字段及 vtable | F1/F2、R69 |
| 各宿主里的显示名/包名字符串 | 仅在没走宏时 | `grep -ri <旧名>` 检查 |

## 三、怎样自动识别「通用」与「改版特定」

```bash
# 通用 = 不含改版名的文件；含改版名的都要走参数化
grep -rli "<改版名>\|<包名>" --include='*.c' --include='*.h' --include='*.m' \
     --include='*.py' --include='*.sh' --include='*.yml' . | grep -v .git
```

判定规则：
- **不含改版名**且不含目标构建专属地址、偏移或其他二进制参数 → 通用文件，直接拷（S1）。
- 光标几何与放置判定中即使没有改版名或 `GUEST_` 前缀，原生地址、字段、vtable 仍需按目标库重定位（R69）；宿主绘制逻辑可复用。
- **含改版名** → 看它是否能用数据生成（`gen-game-header.py` / 模板占位符）；能则参数化，不能才逐个改。
- 描述上游机制的技术注释（如 “Thyme 1.0.thy 是……”）可以保留，不算残留（`check-repo` 有灰名单）。
