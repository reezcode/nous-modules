#!/usr/bin/env python3
"""Checks every module, and says what a reviewer should look at.

    tools/check.py                      # all of them
    tools/check.py --base origin/main   # also: what changed since, and is its version higher?
"""

import argparse
import os
import subprocess
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # (python -I leaves it out)
from store import ROOT, Bad, read_all, read_blocked


def before(root, base, module, file):
    """A module's file as it was at `base`, or None."""
    done = subprocess.run(["git", "show", f"{base}:modules/{module}/{file}"], cwd=root, capture_output=True, check=False)
    return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else None


def grants(m):
    """What a module may do: the parts people are asked about when an update changes them."""
    view = m.get("view", {})
    return {
        "reads": m["api"]["base"],
        "headers": m["api"].get("headers", {}),
        "key in the address": m["api"].get("key_param"),
        "key": m.get("key"),
        "key page": m.get("key_help"),
        "actions": m.get("actions", []),
        "opens": [view.get("link", ""), view.get("row", {}).get("link", "")],
    }


def main():
    args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("--base", help="the commit to compare with")
    args.add_argument("--root", type=Path, default=ROOT, help="where modules/ and blocked.toml are")
    a = args.parse_args()
    base, root = a.base, a.root
    modules, bad = read_all(root / "modules")
    try:
        read_blocked(root / "blocked.toml")
    except Bad as why:
        bad.append(("blocked.toml", str(why)))

    report = []
    for m in modules:
        manifest, store = m["manifest"], m["store"]
        now = grants(manifest)
        old_text = before(root, base, m["id"], "module.toml") if base else None
        if base and old_text is None:
            report.append(f"### 🆕 {m['id']} by @{store['author']}\n")
        elif base:
            files = {f: before(root, base, m["id"], f) for f in ("module.toml", "store.toml", "sample.json")}
            same = all(files[f] == (root / "modules" / m["id"] / f).read_text("utf-8") for f in files)
            if same:
                continue
            old_version = tomllib.loads(files["store.toml"] or "version = 0").get("version", 0)
            if store["version"] <= old_version:
                bad.append((m["id"], f"it changed, so store.toml's version must be over {old_version}"))
            report.append(f"### ✏️ {m['id']} by @{store['author']}: version {old_version} → {store['version']}\n")
            was = grants(tomllib.loads(old_text))
            for what in now:
                if now[what] != was[what]:
                    report.append(f"- ⚠️ **{what} changed.** People who have it will be asked. Was `{was[what]}`")
        else:
            report.append(f"### {m['id']} by {store['author']}, version {store['version']}\n")
        for what, value in now.items():
            if value and value != ["", ""]:
                report.append(f"- {what}: `{value}`")
        report.append("")

    for name, why in bad:
        report.append(f"- ❌ **{name}**: {why}")
        plain = f"{name}: {why}".replace("%", "%25").replace("\r", " ").replace("\n", " ")
        print(f"::error::{plain}" if os.environ.get("GITHUB_ACTIONS") else f"{name}: {why}", file=sys.stderr)
    text = "\n".join(report) or "No module changed."
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    print(text)
    print(f"\n{len(modules)} modules are fine, {len(bad)} problems.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
