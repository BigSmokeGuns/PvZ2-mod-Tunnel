#!/usr/bin/env python3
"""Fill the README templates from a small JSON of answers (S4 of the pipeline).

Usage:
  render-readme.py <answers.json> <out-dir>

Answers (all strings unless noted):
  mod_name, mod_author, host_author, repo_url, repo_slug, game_version,
  app_version, platforms, include_game_files (bool), license,
  workflow_name, app_files_note, app_files_note_zh, install_steps,
  install_steps_zh, build_steps, build_steps_zh

Writes <out-dir>/README.md and <out-dir>/README.zh-CN.md. Fails if any
{{PLACEHOLDER}} is left unfilled.
"""
import json
import re
import sys
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent


def render(template: str, values: dict) -> str:
    out = template
    for k, v in values.items():
        out = out.replace("{{" + k + "}}", str(v))
    left = re.findall(r"\{\{[A-Z0-9_]+\}\}", out)
    if left:
        sys.exit("unfilled placeholders: " + ", ".join(sorted(set(left))))
    return out


def main() -> int:
    if len(sys.argv) != 3:
        sys.exit(__doc__.strip().splitlines()[-1])
    answers = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out_dir = Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)

    v = dict(answers)
    v["MOD_NAME"] = v.get("mod_name", "")
    v["MOD_NAME_URI"] = urllib.parse.quote(v["MOD_NAME"])
    for key in ("mod_author", "host_author", "repo_url", "repo_slug", "game_version",
                "app_version", "platforms", "license", "workflow_name"):
        v[key.upper()] = v.get(key, "")
    v["LICENSE_BADGE"] = str(v.get("license", "")).replace("-", "--")
    v["INCLUDE_GAME_FILES"] = "yes" if v.get("include_game_files") else "no"
    for key in ("app_files_note", "install_steps", "build_steps"):
        v[key.upper()] = v.get(key, "")
    for key in ("app_files_note_zh", "install_steps_zh", "build_steps_zh"):
        v[key.upper()] = v.get(key, "")

    for tmpl, dst in (("README.template.md", "README.md"),
                      ("README.zh-CN.template.md", "README.zh-CN.md")):
        text = (HERE / tmpl).read_text(encoding="utf-8")
        (out_dir / dst).write_text(render(text, v), encoding="utf-8")
        print("wrote", out_dir / dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
