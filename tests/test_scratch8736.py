"""Looks > Build > Pick every piece: a look built from scratch from his own closet (.87.36).

David, 28 Nov 2026, on Looks > Build: "Should be able to build a look from scratch from my closet no?", then
"Actually continue this doesn't exist for my own wardrobe". Build only offered one piece to style around.

Build now starts with "Pick every piece". It opens a blank outfit (Top, Bottoms, Shoes, Jacket), and each slot picks
from his closet only; "Add Shop pieces too" brings the Shop back. See it on me sends the outfit to the try-on (a
local mock here). Back returns to Looks.
"""
import json
import sys

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/"
MOCK = URL.rstrip("/") + "/__mock_tryon8736"
PHOTO = "assets/photos/2f6757ee2dbc.jpg"
CLOSET = [
    {"id": "sh", "name": "White Oxford Shirt", "category": "Shirts", "colourName": "White", "colourHex": "#f7f5ef", "photo": PHOTO},
    {"id": "ch", "name": "Stone Cotton Chino", "category": "Trousers", "colourName": "Stone", "colourHex": "#c9b896", "photo": PHOTO},
    {"id": "lf", "name": "Dark Brown Suede Penny Loafers", "category": "Shoes", "colourName": "Dark brown", "colourHex": "#4a2e1f", "photo": PHOTO},
    {"id": "bz", "name": "Navy Linen Blazer", "category": "Blazers", "colourName": "Navy", "colourHex": "#1f2a44", "photo": PHOTO},
]
SLOTS = """() => [...document.querySelectorAll('#ins-dress841 [data-dm-slot]')].map(s => ({ slot: s.getAttribute('data-dm-slot'),
  name: s.querySelector('.dm-cur841 span:last-child').textContent, news: s.querySelectorAll('[data-dm-from="new"]').length }))"""


def run(browser):
    ctx = browser.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True, service_workers="block")
    tryons = []

    def route(r):
        u = r.request.url
        if u.startswith(MOCK):
            if r.request.method == "POST":
                tryons.append(json.loads(r.request.post_data or "{}"))
            return r.fulfill(status=200, content_type="application/json", body=json.dumps({"id": "job1", "status": "queued", "steps": 4, "step": 1}))
        if u.startswith(URL) and r.request.method == "GET":
            return r.continue_()
        return r.abort()

    ctx.route("**/*", route)
    ctx.add_init_script("localStorage.setItem('wardrobe.items'," + json.dumps(json.dumps(CLOSET)) + ");"
                        "localStorage.setItem('wardrobe.tryonurl'," + json.dumps(MOCK) + ");"
                        "localStorage.setItem('wardrobe.sync', JSON.stringify({ key: 'test-placeholder', acct: 'TEST', last: 0, snap: {}, st: {}, tomb: {}, dirty: {}, status: 'test' }));")
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(URL, wait_until="load")
    page.wait_for_function("() => window.__appRan850 === true && typeof switchTab === 'function' && typeof viewBack === 'function'", timeout=60000)
    page.evaluate("() => switchTab('looks')")
    page.wait_for_timeout(500)
    page.evaluate("() => document.getElementById('outfits-build').click()")
    page.wait_for_selector("#build-sheet:not([hidden]) [data-build-door='scratch']", timeout=10000)
    doors = page.evaluate("() => [...document.querySelectorAll('#build-sheet [data-build-door]')].map(b => b.getAttribute('data-build-door'))")
    assert doors[0] == "scratch", ("Pick every piece is not the first way to build", doors)
    page.locator("#build-sheet [data-build-door='scratch']").tap()
    page.wait_for_selector("#ins-dress841 .dm-scratch8736", timeout=10000)

    # a blank outfit, closet only
    s = page.evaluate(SLOTS)
    assert [x["name"] for x in s] == ["Pick one", "Pick one", "Pick one", "No jacket"], ("the outfit does not start blank", s)
    assert not any(x["news"] for x in s), ("a slot offers Shop pieces", s)

    for slot, name in (("top", "White Oxford Shirt"), ("bottom", "Stone Cotton Chino"), ("shoes", "Dark Brown Suede Penny Loafers"), ("layer", "Navy Linen Blazer")):
        page.locator("[data-dm-pick='%s'][data-dm-from='mine']" % slot).tap()
        page.wait_for_selector("#dm-sheet841:not([hidden]) [data-dm-choose]", timeout=10000)
        head = page.evaluate("() => document.querySelector('#dm-sheet841 h3').textContent")
        assert head.startswith("Your "), ("the picker is not his closet", head)
        page.evaluate("n => [...document.querySelectorAll('#dm-sheet841 [data-dm-choose]')].find(x => x.textContent.indexOf(n) !== -1).click()", name)
        page.wait_for_timeout(200)
    s = page.evaluate(SLOTS)
    want = ["White Oxford Shirt", "Stone Cotton Chino", "Dark Brown Suede Penny Loafers", "Navy Linen Blazer"]
    assert all(w in x["name"] for w, x in zip(want, s)), s
    assert not any(x["news"] for x in s), s

    page.evaluate("() => document.querySelector('[data-dm-go]').click()")
    for _ in range(40):
        if tryons:
            break
        page.wait_for_timeout(250)
    assert tryons and len(tryons[-1]["items"]) == 4, ("See it on me did not send the four pieces", tryons[-1:] and len(tryons[-1]["items"]))

    # the Shop can be added back
    page.evaluate("() => { const c = document.querySelector('.tryon-cancel, [data-tryon-close], #tryon-close'); if (c) c.click(); }")
    page.locator("[data-dm-mix8736]").tap()
    page.wait_for_timeout(200)
    assert all(x["news"] for x in page.evaluate(SLOTS)), "Add Shop pieces too did not bring New back"

    # Back returns to Looks
    page.evaluate("() => viewBack()")
    page.wait_for_timeout(600)
    tab = page.evaluate("() => currentTab")
    assert tab == "looks", ("Back did not return to Looks", tab)
    assert not errors, errors
    ctx.close()


with sync_playwright() as pw:
    for engine in (pw.chromium, pw.webkit):
        b = engine.launch()
        run(b)
        b.close()
print("Confirmed: Looks > Build starts with Pick every piece; it opens a blank outfit picked from his closet only, "
      "See it on me sends the four pieces, Add Shop pieces too brings the Shop back, and Back returns to Looks")
