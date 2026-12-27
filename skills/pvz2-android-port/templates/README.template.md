<h1 align="center">{{MOD_NAME}}-Darwin</h1>

{{BANNER}}

<p align="center"><a href="README.zh-CN.md">中文（简体）</a></p>

<p align="center"><b>PvZ2: {{MOD_NAME}} on {{PLATFORMS}}.</b><br>No jailbreak, no JIT, no emulator.</p>

<p align="center">
  <a href="{{REPO_URL}}"><img alt="Game version" src="https://img.shields.io/badge/PvZ2%20{{MOD_NAME_URI}}%20{{GAME_VERSION}}-2ea44f"></a>
  <a href="{{REPO_URL}}/actions"><img alt="Build" src="https://img.shields.io/github/actions/workflow/status/{{REPO_SLUG}}/{{WORKFLOW_NAME}}?label=build"></a>
  <a href="{{REPO_URL}}/blob/main/LICENSE"><img alt="Licence" src="https://img.shields.io/badge/licence-{{LICENSE_BADGE}}-8a3ffc"></a>
</p>

---

## Credits / 作者

- **Mod 原作者 (original mod author):** {{MOD_AUTHOR}}
- **移植作者 (port author):** {{HOST_AUTHOR}}
- **移植仓库 (port repository):** {{REPO_URL}}

## What this is

PvZ2: {{MOD_NAME}} {{GAME_VERSION}} on {{PLATFORMS}}. The game's Android code is converted
ahead of time into ordinary code for each system, so it runs like any other app.

- Game version: {{GAME_VERSION}}
- App version: {{APP_VERSION}}
- Platforms: {{PLATFORMS}}
- Includes game files (APK/OBB) in the download: **{{INCLUDE_GAME_FILES}}**

{{APP_FILES_NOTE}}

## Versions

| Kind | Version | Author |
|---|---|---|
| Game (mod) | {{GAME_VERSION}} | {{MOD_AUTHOR}} |
| Port app | {{APP_VERSION}} | {{HOST_AUTHOR}} |

The mod's author made the game modification; the port author made this Apple/Windows port.
See the [Releases]({{REPO_URL}}/releases) page for each version's notes.

## Status

{{STATUS_EN}}

## Installing the game

### Step 1: Obtain APK and OBB from the official mod community

{{COMMUNITY_EN}}

{{INSTALL_STEPS}}

## Build it yourself

{{BUILD_STEPS}}

## Limits

- iOS 15.5 or later, and the IPA has to be signed for your device with whatever you normally use.
- Game files are never in this repository and never will be. You need your own copy of the mod.
- Your saves may not be fully compatible with the Android version. Starting a new game is recommended.

## Licence

{{LICENSE}}, because this is a derivative of the upstream porting project. If you hand out a
build, hand out the source with it.

Plants vs. Zombies 2 and its assets belong to EA and PopCap. Official releases use the Slim format; players supply their own game files.
