#!/usr/bin/env python3
"""Rebuilds the team page and picture of every example after a template change."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "plugins" / "startup-kickoff" / "scripts"))
import startup_kickoff as st  # noqa: E402

for config in HERE.glob("*/config.json"):
    _, files = st.make_files(st.check(json.loads(config.read_text(encoding="utf-8"))))
    for name in ("TEAM.md", "team.svg"):
        (config.parent / name).write_bytes(files[f"docs/team/{name}"].encode("utf-8"))
    print(f"Refreshed {config.parent.name}")
