#!/usr/bin/env python3
"""Tests of what goes in the store and what doesn't. Nothing to install: tools/test.py"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from store import ROOT, Bad, read, read_all

MODULE = """name = "News"
key = "token"
key_help = "https://news.example.org/keys"
[api]
base = "https://api.example.org/v1"
headers = { Authorization = "Bearer {key}" }
[fetch]
path = "/top"
items = "items"
[view.row]
text = "{title}"
link = "https://news.example.org/{id}"
"""
STORE = 'line = "The news."\nauthor = "ana"\nversion = 1\nnous = "0.1.0"\n'
SAMPLE = '{"items": [{"id": 1, "title": "Hello"}]}'


class Store(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name) / "modules" / "news"

    def put(self, module=MODULE, store=STORE, sample=SAMPLE):
        self.folder.mkdir(parents=True, exist_ok=True)
        for name, text in (("module.toml", module), ("store.toml", store), ("sample.json", sample)):
            (self.folder / name).write_text(text, "utf-8")
        return self.folder

    def refuses(self, why, **files):
        with self.assertRaisesRegex(Bad, why):
            read(self.put(**files))

    def test_takes_a_good_one(self):
        self.assertEqual(read(self.put())["id"], "news")

    def test_all_here_are_good(self):
        good, bad = read_all(ROOT / "modules")
        self.assertEqual(bad, [])
        self.assertTrue(good)

    def test_refuses_what_could_do_harm(self):
        change = lambda a, b: MODULE.replace(a, b)
        self.assertNotEqual(change("https://api", "http://api"), MODULE)
        self.refuses("no programs", module='run = "main.sh"\n' + MODULE)
        self.refuses("https", module=change("https://api", "http://api"))
        self.refuses("public site", module=change("api.example.org", "127.0.0.1"))
        self.refuses("public site", module=change("api.example.org", "printer.local"))
        self.refuses("public site", module=change("api.example.org", "аpi.example.org"))  # (a Cyrillic а)
        self.refuses("user name", module=change("api.example.org", "github.com@evil.example.org"))
        self.refuses("no `..`", module=change('"/top"', '"/../admin"'))
        self.refuses("must start with /", module=change('"/top"', '"@evil.example.org/"'))
        self.refuses("can't be filled in", module=change("https://news.example.org/{id}", "https://{id}.example.org/"))
        self.refuses("unknown field", module=MODULE + "colour = 1\n")
        self.refuses("never sent", module=change("Bearer {key}", "none"))
        self.refuses("real key", module=change("Bearer {key}", "Bearer ghp_" + "a1B2" * 9))
        self.refuses("one line", module=change('"News"', '"Ne\\nws"'))

    def test_refuses_a_poor_card(self):
        self.refuses("no rows", sample='{"items": []}')
        self.refuses("nothing at", sample="{}")
        self.refuses("line is longer", store=STORE.replace("The news.", "n" * 81))
        self.refuses("version", store=STORE.replace("version = 1", "version = 0"))
        self.refuses("GitHub name", store=STORE.replace("ana", "<b>"))
        (self.put() / "run.sh").write_text("true")
        with self.assertRaisesRegex(Bad, "nothing else"):
            read(self.folder)

    def test_signs_what_nous_can_check(self):
        self.put()
        key = subprocess.run(["openssl", "ecparam", "-name", "prime256v1", "-genkey", "-noout"], capture_output=True, check=True).stdout.decode()
        out = Path(self.tmp.name) / "index.json"
        command = [sys.executable, str(ROOT / "tools/build.py"), "--root", self.tmp.name, "--serial", "5", "--out", str(out)]
        done = subprocess.run(command, env={**os.environ, "NOUS_STORE_KEY": key}, capture_output=True, text=True, check=True)
        self.assertNotIn("PRIVATE", done.stdout + done.stderr)
        index = json.loads(json.loads(out.read_text("utf-8"))["index"])
        self.assertEqual((index["format"], index["serial"], index["modules"][0]["manifest"]), (1, 5, MODULE))


if __name__ == "__main__":
    unittest.main()
