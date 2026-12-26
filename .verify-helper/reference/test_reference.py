"""生成済みの両HTMLを検査する。CIはブラウザから file:// を直接開く。"""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from playwright.sync_api import sync_playwright, expect

import build


def payload(path):
    raw = path.read_text(encoding="utf8")
    return json.loads(raw.split('id="catalog">', 1)[1].split("</script>", 1)[0])


class Reference(unittest.TestCase):
    def test_inventory(self):
        data = payload(OUT/"cpl-offline.html")
        online = payload(OUT/"index.html")
        self.assertTrue(data.pop("offline"))
        self.assertFalse(online.pop("offline"))
        self.assertEqual(data, online)
        items = {x["id"]: x for x in data["items"]}
        self.assertEqual(len(items), len(data["items"]))
        self.assertEqual(data["revision"], build.git("rev-parse","HEAD"))
        self.assertCountEqual((x["path"] for x in items.values()), map(str, Path("library").rglob("*.hpp")))
        indexed = Counter()
        for k, x in items.items():
            path = Path(x["path"])
            self.assertEqual(path.read_bytes(), x["source"].encode("utf8"))
            matches = build.matches_revision(path, x["source"], data["revision"])
            self.assertEqual(matches, x["updated"] != "ローカル変更")
            self.assertEqual(x["include"], f'#include "{x["path"]}"')
            self.assertTrue(x["examples"] and x["use"] and x["limit"] and x["tags"])
            for ref in x["related"] + x["deps"]:
                if not ref.startswith("atcoder/"):
                    self.assertIn(ref, items)
            for test in x["tests"]:
                self.assertTrue(Path(test).is_file())
            for i, api in enumerate(x["api"]):
                indexed[api["name"], k, i] += 1
                self.assertNotIn("return ", api["sig"])
                self.assertNotIn("= delete", api["sig"])
                self.assertTrue(api["sig"] and api["full"])
                if api["kind"] != "EXTERNAL":
                    line = x["source"].splitlines()[api["line"]-1]
                    self.assertIn(api["name"].split("operator")[0].lstrip("~"), line)
        actual = Counter((name, k, i) for name, rows in data["api"].items() for k, i in rows)
        self.assertEqual(indexed, actual)
        # HTMLから逆引きだけでなく宣言ごと消えても検知する。
        headers = build.discover(Path("library"))
        fresh = {k: dict(source=p.read_bytes().decode("utf8"),api=[]) for k,p in headers.items()}
        build.declarations(headers,fresh)
        for k,x in fresh.items():
            self.assertEqual(x["api"],[a for a in items[k]["api"] if a["kind"]!="EXTERNAL"])
        for group in data["groups"]:
            self.assertTrue(group["ids"] and set(group["ids"]) <= items.keys())
        self.assertNotIn("allocate", [a["name"] for a in items["binary_trie"]["api"]])
        self.assertIn("xor_basis", items["binary_trie"]["related"])

    def test_revision_source(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(build, "ROOT", Path(tmp)):
            build.git("init", "-q")
            path = Path("example.hpp")
            header = Path(tmp)/path
            original = "inline int f() { return 1; }\n"
            modified = "inline int f() { return 2; }\n"
            header.write_text(original, encoding="utf8")
            build.git("add", str(path))
            build.git("-c", "user.name=Reference test", "-c", "user.email=ref@example.invalid",
                      "-c", "commit.gpgsign=false", "commit", "-qm", "Fixture")
            revision = build.git("rev-parse", "HEAD")
            self.assertTrue(build.matches_revision(path, original, revision))
            header.write_text(modified, encoding="utf8")
            self.assertFalse(build.matches_revision(path, modified, revision))
            build.git("add", str(path))
            self.assertFalse(build.matches_revision(path, modified, revision))
            header.write_text(original, encoding="utf8")
            self.assertTrue(build.matches_revision(path, original, revision))
            self.assertFalse(build.matches_revision(Path("new.hpp"), original, revision))
            self.assertFalse(build.matches_revision(path, original.replace("\n", "\r\n"), revision))

    def test_metadata_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"meta"
            row = "demo|例|*|数列|取得|固定|静的\n"
            for bad in ["", row*2, row.replace("取得", ""), row.replace("demo", "old")]:
                path.write_text(bad)
                with self.assertRaises(ValueError):
                    build.catalog({"demo": None}, path)
            path.write_text(row)
            entries = build.catalog({"demo": None}, path)
            path.write_text("例|誤ったタグ|条件\n")
            with self.assertRaises(ValueError):
                build.groups(entries, path)
            path.write_text("demo|定数|removed|定数|定数\n")
            entries["demo"]["api"] = []
            with self.assertRaises(ValueError):
                build.comparison(entries, path)

    def test_discovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root/"new_category"/"extra.hpp"
            path.parent.mkdir()
            path.write_text("struct Example {};")
            self.assertEqual(build.discover(root), {"extra":path})
            moved = path.rename(path.with_name("renamed.hpp"))
            self.assertEqual(build.discover(root), {"renamed":moved})
            (root/"renamed.hpp").write_text("")
            with self.assertRaises(ValueError):
                build.discover(root)
            moved.unlink()
            (root/"renamed.hpp").unlink()
            self.assertFalse(build.discover(root))

    def test_api_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            header = Path(tmp)/"demo.hpp"
            for name in ["first", "renamed"]:
                text = f"""
                namespace demo {{
                class S {{
                    void hidden();
                public:
                    int {name}(int x);
                    int {name}(double x);
                    void removed() = delete;
                }};
                }}
                """
                header.write_text(text)
                record = dict(source=text, api=[])
                build.declarations({"demo":header}, {"demo":record})
                self.assertEqual([a["full"] for a in record["api"]],
                                 ["demo::S", f"demo::S::{name}", f"demo::S::{name}"])
                self.assertNotEqual(record["api"][1]["sig"], record["api"][2]["sig"])

    @classmethod
    def setUpClass(cls):
        cls.play = sync_playwright().start()
        cls.browser = cls.play.chromium.launch(executable_path=shutil.which(ARGS.browser))
        cls.addClassCleanup(cls.play.stop)
        cls.addClassCleanup(cls.browser.close)

    def load(self, name="cpl-offline.html", width=1280):
        page = self.browser.new_page(offline=True, viewport={"width":width,"height":850})
        page.set_default_timeout(3500)
        self.addCleanup(page.close)
        errors, requests = [], []
        page.on("pageerror", lambda e: errors.append(str(e)))
        path = OUT/name
        if ARGS.memory:
            url = "http://localhost/"+name
            page.route(url, lambda r: r.fulfill(path=path))
        else:
            url = path.as_uri()
        page.on("request", lambda r: requests.append(r.url) if r.url != url else None)
        page.goto(url)
        self.addCleanup(self.assertEqual, errors, [])
        self.addCleanup(self.assertEqual, requests, [])
        expect(page.locator(".card").first).to_be_visible()
        return page

    def test_search(self):
        page = self.load()
        def ids(query, **opts):
            return page.evaluate("([q,o])=>find(q,o).map(x=>x.item.id)", [query,opts])
        for q, first in {
            "区間 最小値":"sparse_table", "区間 更新":"range_add_fenwick_tree",
            "区間 k番目":"wavelet_matrix", "点更新 区間和":"fenwick_tree",
            "木 パス":"hld", "木 部分木":"euler_tour", "XOR 最大":"binary_trie",
            "XOR 順位":"binary_trie", "動的 連結性":"offline_dynamic_connectivity",
            "文字列 複数パターン":"aho_corasick", "ＢＩＴ":"fenwick_tree",
            '"Fenwick Tree"':"fenwick_tree", "hLd":"hld", "binary_trie":"binary_trie",
            "fenwik":"fenwick_tree", "FenwickTree":"fenwick_tree",
        }.items():
            with self.subTest(q=q):
                self.assertEqual(ids(q)[0],first)
        self.assertFalse(ids("fenwik", fuzzy=False))
        self.assertEqual(ids("HLD OR RMQ -RMQ",mode="exact"),["hld"])
        self.assertCountEqual(ids("HLD | RMQ",mode="exact"),["hld","sparse_table"])
        self.assertEqual(ids("tree",mode="prefix",category="graph",tag="経路復元"),["tree_diameter"])
        self.assertIn("implicit_treap",ids("Implicit AND Treap"))
        self.assertTrue({"binary_trie", "xor_basis"} <= set(ids("max_xor",api=True,mode="exact")))
        self.assertEqual(ids("lower_bound",api=True,mode="exact")[:2],["ordered_set"]*2)
        ranked = ids("prod",api=True)
        exact = ids("prod",api=True,mode="exact")
        self.assertEqual(ranked[:len(exact)], exact)
        self.assertIn("binary_trie", ids("kth",api=True,mode="exact"))
        self.assertEqual(ids("FenwickTree::sum",api=True,mode="exact"),["fenwick_tree"]*2)
        self.assertTrue({"rollback_union_find", "xor_basis"} <= set(ids("merge",api=True,mode="exact")))
        self.assertIn("point",ids("cpl::geometry::cross",api=True))
        self.assertNotIn("binary_trie", ids("allocate",api=True))
        self.assertFalse(ids('"Tree Fenwick"'))
        self.assertIn("fenwick_tree",ids("加法単位元"))
        self.assertIn("fenwick_tree",ids("tree.sum(0,"))
        self.assertIn("hld",ids("library/graph/hld.hpp"))
        for status in {x["status"] for x in payload(OUT/"index.html")["items"]}:
            expected = [x["id"] for x in payload(OUT/"index.html")["items"] if x["status"] == status]
            self.assertCountEqual(ids("",status=status),expected)
        page.locator("#q").fill("fenw")
        expect(page.locator("#suggestions")).to_contain_text("Fenwick Tree")
        page.locator("#suggestions button").first.click()
        expect(page.locator("#q")).to_have_value("Fenwick Tree")
        page.locator("#q").fill('<img src=x onerror="alert(1)">')
        page.keyboard.press("Enter")
        self.assertEqual(page.locator("img").count(),0)

    def test_interaction(self):
        p = self.load()
        p.locator("#q").fill("prod")
        p.keyboard.press("Enter")
        expect(p.locator("mark").first).to_be_visible()
        p.locator('[data-id="api"]').first.click()
        expect(p.locator("#heading")).to_have_text("API逆引き")
        p.locator("#advanced").click()
        p.select_option("#mode", "exact")
        count = len(payload(OUT/"index.html")["api"]["prod"])
        self.assertGreaterEqual(count, 2)
        expect(p.locator("#count")).to_have_text(f"{count} 件のAPI")
        p.get_by_role("link",name="Sparse Table",exact=True).click()
        expect(p.locator(".panel h1")).to_have_text("Sparse Table")
        p.locator('#content .star').click()
        p.locator('[data-action="back"]').click()
        expect(p.locator("#q")).to_have_value("prod")
        expect(p.locator("#mode")).to_have_value("exact")
        p.locator('[data-id="all"]').first.click()
        p.locator("#q").fill("")
        p.locator(".card .compareBtn").first.click()
        p.locator(".card .compareBtn").nth(1).click()
        p.locator('#sidebar [data-id="compare"]').click()
        expect(p.locator("th[scope=col]")).to_have_count(2)
        p.reload()
        expect(p.locator("th[scope=col]")).to_have_count(2)
        p.locator('[data-action="group"]').first.click()
        expect(p.locator("table")).to_contain_text("冪等")
        p.locator('#sidebar [data-id="favorites"]').click()
        expect(p.locator(".card h2")).to_have_text("Sparse Table")
        initial=p.evaluate("document.documentElement.classList.contains('dark')")
        p.locator('[data-action="theme"]').click()
        p.reload()
        self.assertEqual(p.evaluate("document.documentElement.classList.contains('dark')"), not initial)
        p.locator(".card h2 a").click()
        expect(p.locator(".panel")).to_contain_text("sparse_table.hpp")
        p.locator("summary").filter(has_text="ソースコード").click()
        expect(p.locator(".panel details[open] .code pre").last).to_contain_text("class SparseTable")
        self.assertFalse(p.locator('a[href^="http"]').count())

    def test_copy(self):
        p = self.load()
        p.evaluate("""() => Object.defineProperty(navigator, "clipboard", {
            value: {writeText: async text => { window.copied = text; }}
        })""")
        p.locator('.card[data-item="fenwick_tree"] [data-action="include"]').click()
        self.assertEqual(p.evaluate("window.copied"), '#include "library/data_structure/fenwick_tree.hpp"')
        p.locator('.card[data-item="fenwick_tree"] h2 a').click()
        source = payload(OUT/"cpl-offline.html")
        header = next(x for x in source["items"] if x["id"] == "fenwick_tree")
        if header["updated"] != "ローカル変更":
            p.locator('[data-action="fixed"]').click()
            self.assertEqual(p.evaluate("window.copied"),
                             f"{build.REPO}/blob/{build.git('rev-parse','HEAD')}/library/data_structure/fenwick_tree.hpp")
        p.locator("summary").filter(has_text="ソースコード").click()
        p.locator("details[open] .code button").last.click()
        self.assertEqual(p.evaluate("window.copied"), Path("library/data_structure/fenwick_tree.hpp").read_text())
        p.locator('[data-action="share"]').click()
        self.assertTrue(p.evaluate("window.copied").endswith("/reference/#id=fenwick_tree"))

    def test_source_without_fixed_url(self):
        # Pages 版でも、コミットと内容が異なるヘッダのURLは表示しない。
        p = self.load("index.html")
        for record in payload(OUT/"index.html")["items"]:
            if record["updated"] != "ローカル変更":
                continue
            p.evaluate("id => { location.hash = new URLSearchParams({id}); }", record["id"])
            expect(p.locator(".panel")).to_contain_text("未コミットの変更あり")
            expect(p.locator('[data-action="fixed"], [data-action="live"], .panel a[target="_blank"]')).to_have_count(0)
            self.assertEqual(p.locator("details").filter(has_text="ソースコード").locator("pre code").text_content(), record["source"])

    def test_mobile_and_pages(self):
        p = self.load("index.html",390)
        expect(p.locator("a[download]")).to_have_attribute("href","cpl-offline.html")
        p.locator("#menu").click()
        p.locator('#sidebar [data-id="graph"]').click()
        expect(p.locator("#category")).to_have_value("graph")
        p.locator('.card[data-item="hld"] h2 a').click()
        expect(p.locator(".panel h1")).to_be_visible()
        if build.matches_revision(Path("library/graph/hld.hpp"), Path("library/graph/hld.hpp").read_bytes().decode("utf8"), build.git("rev-parse","HEAD")):
            expect(p.locator('.panel a[href^="https://github.com/"]').first).to_have_attribute(
                "href", f"{build.REPO}/blob/{build.git('rev-parse','HEAD')}/library/graph/hld.hpp")
        self.assertTrue(p.evaluate("document.documentElement.scrollWidth <= innerWidth"))


if __name__ == "__main__":
    os.chdir(build.ROOT)
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("build/reference"))
    parser.add_argument("--browser", default="chromium")
    parser.add_argument("--memory", action="store_true", help="file: が禁止された環境用。通信遮断下でHTMLを直接供給")
    ARGS = parser.parse_args()
    OUT = ARGS.output.resolve()
    unittest.main(argv=[__file__], verbosity=2)
