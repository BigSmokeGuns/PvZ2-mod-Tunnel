# GitHub 工作流与发布模板（S5）

仓库 `.github/workflows/` 应包含（以 <MOD> 为改版名，`<mod>.yml` 为文件名）：

| 文件 | 作用 | 触发 |
|---|---|---|
| `check.yml` | `bash scripts/check-repo.sh`（仓库一致性门禁） | push main / PR |
| `<mod>.yml` | macOS 出 iOS/Mac：`fetch-inputs` → `build.sh --ios --slim` → 上传 artifact | workflow_dispatch |
| `windows-<mod>.yml` | x64 交叉编译 → 打包 zip → Windows 冒烟 → 可选发布 | workflow_dispatch |
| `publish-ios.yml` | 把 `<mod>.yml` 的 `.ipa` 发到 `ios-v<版本>` release | workflow_dispatch |
| `angle-windows.yml` | 编译 ANGLE DLL（Windows zip 依赖其产物） | workflow_dispatch |

## 关键约束

1. **slim 与 full 的选择（S0 的 Q2）**：
   - `slim`：`build.sh` 加 `--slim`（产物无 APK/OBB，首次打开引导导入）。
   - `full`：`build.sh` 不加 `--slim`（产物含 APK/OBB）。
2. **`build-inputs` 草稿 release**：上传 APK 与 OBB 两个资产，资产名必须与
   `data/game-<版本>.json` 的 `inputs.apk_asset` / `inputs.obb_asset` 完全一致。
   - **GitHub 会丢弃资产名里的非 ASCII 字符**，用纯 ASCII 名（如 `1.0_<slug>.apk`）。
3. **运行顺序**：首次先跑 `angle-windows.yml`（产出 `angle-windows-x64`），
   再跑 `windows-<mod>.yml`；iOS 主流程不依赖 ANGLE。
4. **发布**：一个版本一条 release（`v<版本>`），双平台文件同 tag；或 iOS 用 `ios-v<版本>`。
   README 与仓库 About 里写明 mod 原作者与移植作者（见 S4）。
5. **README 生成**：用 `templates/render-readme.py templates/answers.json <repo>` 填入占位符，
   不要手写后再忘记改。

## 仓库 About 描述（来自 S4）

```
PvZ2: {{MOD_NAME}} {{GAME_VERSION}} on {{PLATFORMS}} (no jailbreak, no JIT, no emulator)
```

## 若 Q3 = 不创建仓库

跳过本文件的所有网络操作；仅在本地交付 `.github/workflows/` 骨架与 README，
把 `git remote add` / `gh repo create` / `gh release create` 留作给用户的命令清单。
