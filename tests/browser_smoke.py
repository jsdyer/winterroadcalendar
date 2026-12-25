"""Exercise an accessible chart, navigation and its no-JavaScript route records at the Pages path."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


def main():
    screenshots = ROOT/"browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(ROOT/"dist",Path(tmp)/"winterroadcalendar")
        server = ThreadingHTTPServer(("127.0.0.1",0),partial(QuietHandler,directory=tmp))
        threading.Thread(target=server.serve_forever,daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/winterroadcalendar/"
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
                page = browser.new_page(viewport={"width":1280,"height":900})
                errors = []
                page.on("pageerror",lambda err: errors.append(str(err)))
                for width in (320,1120):
                    page.set_viewport_size({"width":width,"height":850})
                    page.goto(url+"?pair=D.1997.2003&match=close#winters")
                    page.locator("#win-answer").wait_for()
                    assert "50 more days" in page.locator("#win-answer").inner_text()
                    for kind in ("open","length","close"):
                        page.locator(f'[data-match="{kind}"]').click()
                        before=page.url
                        page.locator("#win-next").click()
                        assert page.url!=before and "match="+kind in page.url
                    page.locator("#winters summary").click()
                    assert page.locator("#win-body tr").count()==33
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                page.set_viewport_size({"width":1280,"height":900})
                page.goto(url)
                page.locator("#detail").wait_for()
                assert page.locator("#plot .bar").count()==4
                assert "154" in page.locator("#facts").inner_text()
                page.screenshot(path=screenshots/"desktop.png")
                page.locator("#season").select_option("2006")
                conflicted = page.get_by_role("button",name="Peel River Crossing,",exact=False)
                conflicted.focus()
                conflicted.press("Enter")
                assert "out of order" in page.locator("#detail-note").inner_text()
                assert conflicted.get_attribute("aria-pressed")=="true"
                assert conflicted.evaluate("(b)=>b===document.activeElement")
                page.locator("#category").select_option("Private Mining Roads")
                assert page.locator(".plot-row").count()==1
                page.locator("label").filter(has_text="Across winters").click()
                page.locator("#route").select_option("whati-winter-road")
                page.locator("#window").select_option("all")
                assert page.locator(".plot-row").count()>=32
                page.get_by_role("button",name="2024–25,",exact=False).click()
                assert "highway" in page.locator("#detail-note").inner_text().lower()
                page.reload();page.locator("#detail").wait_for()
                assert page.locator("#route").input_value()=="whati-winter-road"
                page.locator("#route-history").click()
                assert "Whatì" in page.locator("h1").inner_text()
                assert page.locator("tbody tr").count()>=32
                page.set_viewport_size({"width":390,"height":844})
                page.goto(url);page.locator("#detail").wait_for()
                assert page.locator(".plot-row").first.bounding_box()["y"]<844
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                page.screenshot(path=screenshots/"mobile.png")
                page.locator(".plot-row").first.click()
                assert "Fort Simpson" in page.locator("#detail-title").inner_text()
                page.locator("label").filter(has_text="Across winters").click()
                page.locator("#route").select_option("dettah-ice-road")
                assert page.locator(".bar").count()==8
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                plain = browser.new_page(java_script_enabled=False)
                plain.goto(url+"results/mackenzie-river-crossing-at-tsiigehtchic/")
                assert "154" in plain.locator("tbody tr").first.inner_text()
                assert not errors,errors
                browser.close()
        finally:
            server.shutdown()
    print("Passed calendar, keyboard, source conflicts, filters, deep link, no-JS route guide and mobile checks.")


if __name__=="__main__":
    main()
