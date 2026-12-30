"""What a module must be to go in the store. Used by check.py and build.py.

Only Python's standard library (3.11 or later), so nothing from elsewhere runs in the job that
holds the signing key.
"""

import json
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = {"module.toml", "store.toml", "sample.json"}
MAX_FILE = 16 * 1024
MAX_ROWS = 6

# What Nous reads, and nothing else: a field it doesn't know stops the module there too.
FIELDS = {
    "": {"name", "symbol", "tint", "priority", "key", "key_help", "api", "fetch", "view", "actions"},
    "api": {"base", "headers", "key_param"},
    "fetch": {"path", "every", "items"},
    "view": {"title", "subtitle", "value", "link", "show", "max", "rows", "notify", "row"},
    "view.row": {"id", "text", "tag", "tag_tint", "tints", "link", "click"},
    "actions": {"name", "method", "path", "body", "row"},
}
STORE_FIELDS = {"line", "author", "version", "nous"}
METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE"}
COLOURS = {"white", "gray", "grey", "secondary", "green", "orange", "red", "blue", "yellow", "purple", "pink", "teal"}

ID = re.compile(r"[a-z0-9_-]{1,32}")
HOST = re.compile(r"(?=.{4,253}$)([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z][a-z0-9-]*[a-z0-9]")
HEADER = re.compile(r"[A-Za-z0-9_-]{1,64}")
AUTHOR = re.compile(r"[A-Za-z0-9]([A-Za-z0-9-]{0,38})")
VERSION = re.compile(r"\d+\.\d+\.\d+")
SECRETS = re.compile(
    r"\b(gh[pousr]_|github_pat_|glpat-|xox[abprs]-|sk-|sk_live_|rk_live_|ntn_|secret_|AKIA|AIza)[A-Za-z0-9_-]{12,}"
    r"|Bearer\s+[A-Za-z0-9._-]{16,}|PRIVATE KEY"
)
PRIVATE_HOSTS = (".local", ".localhost", ".internal", ".lan", ".home", ".arpa", ".test", ".example", ".invalid", ".onion")


class Bad(Exception):
    """Why a module can't go in, in words its author can act on."""


def need(ok, why):
    if not ok:
        raise Bad(why)


def text(value, what, most, empty=False):
    need(isinstance(value, str), f"{what} must be text")
    need(empty or value.strip(), f"{what} is empty")
    need(len(value) <= most, f"{what} is longer than {most} characters")
    need(value.isprintable(), f"{what} must be one line of plain text")
    return value


def fields(table, allowed, where):
    need(isinstance(table, dict), f"{where or 'module.toml'} must be a table")
    unknown = sorted(set(table) - allowed)
    need(not unknown, f"unknown field {', '.join(unknown)}" + (f" in [{where}]" if where else ""))


def host_of(link, what):
    text(link, what, 512)
    need(link.startswith("https://"), f"{what} must start with https://")
    host = re.split(r"[/?#]", link[8:], maxsplit=1)[0]
    need("@" not in host, f"{what}: no user name in the address")
    name, _, port = host.partition(":")
    need(HOST.fullmatch(name) and not name.endswith(PRIVATE_HOSTS), f"{what}: {host or 'nothing'} isn't a public site's name")
    need(not port or port.isdigit(), f"{what}: {port} isn't a port")
    return host


def path(value, what):
    text(value, what, 1024)
    need(value.startswith("/"), f"{what} must start with /")
    need(".." not in re.split(r"[/?#]", value), f"{what}: no `..`")


def template_link(value, what):
    """A link that may hold {placeholders}, or be one."""
    text(value, what, 512, empty=True)
    if value and not value.startswith("{"):
        need(value.startswith("https://"), f"{what} must start with https://")
        host = re.split(r"[/?#]", value[8:], maxsplit=1)[0]
        need("{" not in host, f"{what}: the site's name can't be filled in, only what follows it")
        host_of(value.split("{")[0], what)


def colour(value, what):
    text(value, what, 64, empty=True)
    need(not value or value.lower() in COLOURS or value.startswith("{") or re.fullmatch(r"#[0-9A-Fa-f]{6}", value), f"{what}: {value} isn't a colour Nous knows")


def check_manifest(m):
    fields(m, FIELDS[""] | {"run"}, "")
    need("run" not in m, "the store takes no programs (`run`), only modules that read an API")
    text(m.get("name"), "name", 40)
    need(re.fullmatch(r"[a-z0-9.]{1,48}", m.get("symbol", "puzzlepiece")), "symbol must be an SF Symbol's name, like star.fill")
    colour(m.get("tint", ""), "tint")
    if "priority" in m:
        need(type(m["priority"]) is int and 1 <= m["priority"] <= 44, "priority must be 1 to 44")
    if "key" in m:
        text(m["key"], "key", 60)
        need("key_help" in m, "a module that needs a key needs `key_help`: the page where people make one")
        host_of(m["key_help"], "key_help")
    need("api" in m and "fetch" in m, "needs [api] and [fetch]")

    api, fetch, view = m["api"], m["fetch"], m.get("view", {})
    fields(api, FIELDS["api"], "api")
    host_of(api.get("base"), "api.base")
    need(not re.search(r"[?#{]", api["base"]), "api.base: a plain address, with no ?, # or {")
    need(".." not in api["base"].split("/"), "api.base: no `..`")
    headers = api.get("headers", {})
    need(isinstance(headers, dict), "api.headers must be a table")
    for name, value in headers.items():
        need(HEADER.fullmatch(name), f"header {name}: letters, digits, - and _")
        text(value, f"header {name}", 1024, empty=True)
    if "key_param" in api:
        need(isinstance(api["key_param"], str) and HEADER.fullmatch(api["key_param"]), "api.key_param: letters, digits, - and _")
    sends_key = "key_param" in api or any("{key}" in v for v in headers.values())
    need(sends_key == ("key" in m), "`key` is set but never sent" if "key" in m else "{key} is sent but `key` isn't set")

    fields(fetch, FIELDS["fetch"], "fetch")
    path(fetch.get("path"), "fetch.path")
    every = fetch.get("every", 300)
    need(type(every) is int and 60 <= every <= 86400, "fetch.every: 60 to 86400 seconds")
    text(fetch.get("items", ""), "fetch.items", 200, empty=True)

    fields(view, FIELDS["view"], "view")
    for name in ("title", "subtitle", "value"):
        text(view.get(name, ""), f"view.{name}", 200, empty=True)
    template_link(view.get("link", ""), "view.link")
    need(view.get("show", "items") in {"items", "always", "open"}, "view.show: items, always or open")
    need(type(view.get("notify", False)) is bool, "view.notify: true or false")
    for name, most in (("max", 60), ("rows", 8)):
        need(type(view.get(name, 1)) is int and 1 <= view.get(name, 1) <= most, f"view.{name}: 1 to {most}")

    row = view.get("row", {})
    fields(row, FIELDS["view.row"], "view.row")
    for name in ("id", "text", "tag"):
        text(row.get(name, ""), f"view.row.{name}", 200, empty=True)
    template_link(row.get("link", ""), "view.row.link")
    colour(row.get("tag_tint", ""), "view.row.tag_tint")
    need(isinstance(row.get("tints", {}), dict), "view.row.tints must be a table")
    for name, tint in row.get("tints", {}).items():
        colour(tint, f"tint of {name}")

    actions = m.get("actions", [])
    need(isinstance(actions, list), "actions: write each as [[actions]]")
    for a in actions:
        fields(a, FIELDS["actions"], "actions")
        text(a.get("name"), "an action's name", 40)
        need(a.get("method", "POST") in METHODS, f"action {a['name']}: method is one of {', '.join(sorted(METHODS))}")
        path(a.get("path"), f"action {a['name']}: path")
        need(type(a.get("row", True)) is bool, f"action {a['name']}: row is true or false")
    click = row.get("click", "open")
    need(click == "open" or click in [a["name"] for a in actions], f"view.row.click: open, or an action's name, not {click}")


def check_sample(m, sample):
    rows = sample
    for part in filter(None, m["fetch"].get("items", "").split(".")):
        try:
            rows = rows[int(part)] if isinstance(rows, list) else rows[part]
        except (KeyError, IndexError, ValueError, TypeError):
            raise Bad(f"sample.json has nothing at {m['fetch']['items']} (fetch.items)") from None
    need(isinstance(rows, list) and rows, "sample.json holds no rows: the store shows them in the notch")
    need(len(rows) <= MAX_ROWS, f"sample.json: {MAX_ROWS} rows at most (cut the rest)")


def read(folder):
    """A module's three files, checked. Raises Bad."""
    need(ID.fullmatch(folder.name), "the folder's name: lowercase letters, digits, - and _ (32 at most)")
    there = {p.name for p in folder.iterdir()}
    need(there == FILES, f"the folder holds {', '.join(sorted(FILES))} and nothing else (missing: {sorted(FILES - there)}, extra: {sorted(there - FILES)})")
    raw = {}
    for name in FILES:
        file = folder / name
        need(file.is_file() and not file.is_symlink(), f"{name} must be a plain file")
        need(file.stat().st_size <= MAX_FILE, f"{name} is over {MAX_FILE // 1024} KB")
        try:
            raw[name] = file.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            raise Bad(f"{name} isn't UTF-8 text") from None
        need(not SECRETS.search(raw[name]), f"{name} looks like it holds a real key. Take it out, and revoke it: it has been public")
    try:
        manifest = tomllib.loads(raw["module.toml"])
        store = tomllib.loads(raw["store.toml"])
        sample = json.loads(raw["sample.json"])
    except (tomllib.TOMLDecodeError, json.JSONDecodeError) as e:
        raise Bad(f"can't be read: {e}") from None
    check_manifest(manifest)
    check_sample(manifest, sample)
    fields(store, STORE_FIELDS, "store.toml")
    text(store.get("line"), "store.toml: line", 80)
    need(isinstance(store.get("author"), str) and AUTHOR.fullmatch(store["author"]), "store.toml: author is your GitHub name")
    need(type(store.get("version")) is int and store["version"] >= 1, "store.toml: version is a whole number, from 1")
    need(isinstance(store.get("nous"), str) and VERSION.fullmatch(store["nous"]), 'store.toml: nous is the oldest Nous it works with, like "0.1.0"')
    return {"id": folder.name, "manifest": manifest, "text": raw["module.toml"], "store": store, "sample": sample}


def read_all(folder):
    """Every module, and what is wrong with the ones that aren't right."""
    good, bad = [], []
    for each in sorted(p for p in folder.iterdir() if p.is_dir()):
        try:
            good.append(read(each))
        except Bad as why:
            bad.append((each.name, str(why)))
    return good, bad


def read_blocked(file):
    blocked = tomllib.loads(file.read_text("utf-8")).get("blocked", []) if file.exists() else []
    for b in blocked:
        need(set(b) == {"id", "through", "why"}, "blocked.toml: each has id, through and why")
        need(ID.fullmatch(b["id"]) and type(b["through"]) is int, f"blocked.toml: {b['id']}")
        text(b["why"], f"blocked.toml: why {b['id']} is blocked", 120)
    return blocked
