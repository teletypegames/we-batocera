"""Tests of store.py: the tag badges on the EmulationStation description.

Run from a checkout with the shared core beside it or in WE_CORE:

    WE_CORE=../../engines/we-core python3 -I test_store.py -v
"""

import json
import os
import sys
import unittest
import urllib.error
from unittest import mock

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
if os.environ.get("WE_CORE"):
    sys.path.insert(0, os.path.abspath(os.environ["WE_CORE"]))

import store  # noqa: E402

VOCABULARY = [
    {"key": "content", "label": "Content", "position": 2, "values": [
        {"key": "ai_generated", "label": "AI-generated content", "badgeLabel": "AI-generated", "abbr": "AI", "position": 1},
        {"key": "ai_assisted", "label": "AI-assisted content", "badgeLabel": "AI-assisted", "abbr": "AI/H", "position": 2},
        {"key": "handwritten", "label": "Handwritten content", "badgeLabel": "Handmade", "abbr": "HAND", "position": 3},
    ]},
    {"key": "origin", "label": "Origin", "position": 1, "values": [
        {"key": "original", "label": "Original idea", "badgeLabel": "Original", "abbr": "ORIG", "position": 1},
        {"key": "adaptation", "label": "Adaptation", "badgeLabel": "Adaptation", "abbr": "ADPT", "position": 2},
    ]},
]

CFG = {"store": {"id": "test", "base_url": "https://example.org", "api": {"catalog": "/api/software"}},
       "behavior": {"timeout": 5, "insecure": False}}


def catalog(*softwares):
    release = {"id": 1, "version": "1.0.0", "assets": [{"kind": "package", "path": "/file/a/1.0.0/a-1.0.0.prg"}]}
    return {"softwares": [{"software": dict({"platform": "c64", "status": "released"}, **sw),
                           "latestRelease": release, "releases": [release]} for sw in softwares]}


CFG_SELECT = dict(CFG, catalog={"statuses": ["released"], "only": [], "exclude": []},
                  platforms={"c64": {"system": "c64", "kind": "package", "ext": "", "enabled": True}})


class TagBadgesTest(unittest.TestCase):
    def test_badges_in_vocabulary_order(self):
        self.assertEqual(store.tag_badges(VOCABULARY, {"content": "ai_assisted", "origin": "adaptation"}),
                         ["[Adaptation]", "[AI-assisted]"])

    def test_only_set_tags(self):
        self.assertEqual(store.tag_badges(VOCABULARY, {"content": "handwritten"}), ["[Handmade]"])
        self.assertEqual(store.tag_badges(VOCABULARY, {"origin": None}), [])
        self.assertEqual(store.tag_badges(VOCABULARY, {"origin": "unknown"}), [])
        self.assertEqual(store.tag_badges(VOCABULARY, None), [])

    def test_desc_first_line(self):
        sw = {"desc": " Co-op labyrinth for two. ", "tags": {"origin": "original", "content": "ai_assisted"}}
        self.assertEqual(store.badged_desc(VOCABULARY, sw), "[Original] [AI-assisted]\nCo-op labyrinth for two.")
        self.assertEqual(store.badged_desc(VOCABULARY, {"tags": {"origin": "original"}}), "[Original]")
        self.assertEqual(store.badged_desc(VOCABULARY, {"desc": "Plain."}), "Plain.")


class SelectGamesTest(unittest.TestCase):
    CATALOG = catalog({"name": "ariadne", "desc": "Co-op.", "category": "game",
                       "tags": {"origin": "original", "content": "ai_assisted"}},
                      {"name": "hexium", "desc": "Hexagons."})

    def test_records_carry_the_badges(self):
        games, _ = store.select_games(CFG_SELECT, self.CATALOG, {"c64"}, {"os": "linux", "arch": "x86_64"},
                                      vocabulary=VOCABULARY)
        descs = {g["name"]: g["desc"] for g in games}
        self.assertEqual(descs, {"ariadne": "[Original] [AI-assisted]\nCo-op.", "hexium": "Hexagons."})

    def test_older_engine_leaves_the_description(self):
        games, _ = store.select_games(CFG_SELECT, self.CATALOG, {"c64"}, {"os": "linux", "arch": "x86_64"},
                                      vocabulary=[])
        self.assertEqual({g["name"]: g["desc"] for g in games}, {"ariadne": "Co-op.", "hexium": "Hexagons."})


class FetchVocabularyTest(unittest.TestCase):
    def test_url_under_the_catalog(self):
        self.assertEqual(store.vocabulary_url(CFG), "https://example.org/api/software/vocabulary")

    def test_reads_the_tags(self):
        body = json.dumps({"api": 11, "categories": [], "tags": VOCABULARY}).encode()
        with mock.patch.object(store.ws, "http_get", return_value=(body, "application/json")):
            self.assertEqual(store.fetch_tag_vocabulary(CFG), VOCABULARY)

    def test_older_engine_has_none(self):
        body = json.dumps({"api": 10, "categories": []}).encode()
        with mock.patch.object(store.ws, "http_get", return_value=(body, "application/json")):
            self.assertEqual(store.fetch_tag_vocabulary(CFG), [])
        with mock.patch.object(store.ws, "http_get", side_effect=urllib.error.URLError("404")):
            self.assertEqual(store.fetch_tag_vocabulary(CFG), [])


if __name__ == "__main__":
    unittest.main()
