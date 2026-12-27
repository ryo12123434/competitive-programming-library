"""公開した版を確認し、スマートフォン向けの操作を検証する。"""

import json
import os
from time import sleep

from playwright.sync_api import Error, expect, sync_playwright


def main():
    base = os.environ["PAGE_URL"].rstrip("/") + "/"
    expected = {
        "docs": os.environ["DOCS_REVISION"],
        "reference": os.environ["REFERENCE_REVISION"],
    }
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome")
        page = browser.new_page(**playwright.devices["Pixel 7"])
        marker = base + "pages-build.json?revision=" + expected["reference"]
        # デプロイ完了直後はCDNへの反映を待つ。
        for _ in range(15):
            try:
                response = page.request.get(marker, timeout=10000)
                if response.ok and response.json() == expected:
                    break
            except (Error, ValueError):
                pass
            sleep(5)
        else:
            raise RuntimeError(f"Pages に対象の版が見つかりません: {expected}")

        response = page.goto(base)
        assert response and response.ok, base
        expect(page.get_by_text("Library Files", exact=True)).to_be_visible()
        link = page.get_by_role("link", name="ライブラリ検索・API逆引き・比較")
        expect(link).to_be_visible()
        for header in ("hld", "directed_mst"):
            docs_url = base + f"library/graph/{header}.hpp.html"
            assert page.request.get(docs_url).ok, docs_url

        link.tap()
        expect(page).to_have_url(base + "reference/")
        reference = json.loads(page.locator("#catalog").text_content())
        assert reference["revision"] == expected["reference"]
        assert not reference["offline"]
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

        search = page.locator("#q")
        search.fill("木 パス")
        expect(page.locator(".card").first).to_have_attribute("data-item", "hld")
        page.locator(".card").first.get_by_role("link", name="Heavy-Light Decomposition").tap()
        expect(page.locator(".panel h1")).to_have_text("Heavy-Light Decomposition")
        page.locator("#content [data-action='compare']").tap()
        page.locator("#menu").tap()
        page.locator("#sidebar [data-id='compare']").tap()
        expect(page.locator("table")).to_contain_text("Heavy-Light Decomposition")

        page.locator("#menu").tap()
        page.locator("#sidebar [data-id='api']").tap()
        search.fill("prod")
        expect(page.locator(".apiRow").first).to_contain_text("::prod")

        offline_url = base + "reference/cpl-offline.html"
        response = page.request.get(offline_url)
        assert response.ok, offline_url
        data = json.loads(response.text().split('id="catalog">', 1)[1].split("</script>", 1)[0])
        assert data["revision"] == expected["reference"] and data["offline"]
        print(f"公開版を確認しました: {base}reference/ ({expected})")


if __name__ == "__main__":
    main()
