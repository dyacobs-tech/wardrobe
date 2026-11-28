"""Dress me's "Describe a look" works: it asks DONNA's assistant for one outfit and fills the slots (.87.35).

David, 28 Nov 2026, with a screenshot of Dress me: "Describe a look button doesn't work". It was a placeholder,
switched off since .86.42 ("coming with AI"). It now sends what he typed to the same assistant as Ask DONNA in its
closet mode (David, 28 Nov 2026, on suggestions from his wardrobe: "Change the worker"), and the outfit that comes
back fills Top, Bottoms, Shoes and Jacket from his own pieces. A Shop piece goes in a slot only when he taps New. A
slot the answer leaves out keeps what was there; a failed answer says so and changes nothing. It never adds a turn
to the Ask DONNA chat.

Dress me's try-on note follows the 28 Nov rule ("Button downs should NEVER be tucked into a bathing suit or
drawstring pants!!!!!!"): a shirt over drawstring trousers is drawn untucked, even under a blazer.
The assistant and the try-on are never called: both are caught by a local mock.
"""
import json
import sys

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/"
MOCK = URL.rstrip("/") + "/__mock_tryon8735"
PHOTO = "assets/photos/2f6757ee2dbc.jpg"

CLOSET = [
    {"id": "sh", "name": "White Oxford Shirt", "category": "Shirts", "colourName": "White", "colourHex": "#f7f5ef", "photo": PHOTO},
    {"id": "te", "name": "White Cotton Tee", "category": "Tees", "colourName": "White", "colourHex": "#f7f5ef", "photo": PHOTO},
    {"id": "ch", "name": "Stone Cotton Chino", "category": "Trousers", "colourName": "Stone", "colourHex": "#c9b896", "photo": PHOTO},
    {"id": "dr", "name": "Navy Drawstring Trousers", "category": "Trousers", "colourName": "Navy", "colourHex": "#1f2a44", "photo": PHOTO},
    {"id": "lf", "name": "Dark Brown Suede Penny Loafers", "category": "Shoes", "colourName": "Dark brown", "colourHex": "#4a2e1f", "photo": PHOTO},
    {"id": "bz", "name": "Navy Linen Blazer", "category": "Blazers", "colourName": "Navy", "colourHex": "#1f2a44", "photo": PHOTO},
]
SLOTS = """() => [...document.querySelectorAll('#ins-dress841 [data-dm-slot]')].map(s => ({ slot: s.getAttribute('data-dm-slot'),
  name: s.querySelector('.dm-cur841 span:last-child').textContent, mine: s.querySelector('[data-dm-from="mine"]').getAttribute('aria-pressed') === 'true',
  isNew: s.querySelector('[data-dm-from="new"]').getAttribute('aria-pressed') === 'true' }))"""


def run(browser):
    ctx = browser.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True, service_workers="block")
    asks, tryons, mode = [], [], {"status": 200}

    def route(r):
        u = r.request.url
        if u.startswith(MOCK + "/ask") and r.request.method == "POST":
            asks.append(json.loads(r.request.post_data or "{}"))
            if mode["status"] != 200:
                return r.fulfill(status=mode["status"], content_type="application/json", body=json.dumps({"error": "daily_cap"}))
            ans = {"answer": "Your white oxford and stone chinos with your navy linen blazer for dinner by the sea.", "meta": {"model": "test", "mode": "closet"},
                   "picks": [], "outfit": {"ownedIds": ["sh", "ch", "lf", "bz"], "skuIds": []}}
            return r.fulfill(status=200, content_type="application/json", body=json.dumps(ans))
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
    page.wait_for_function("() => window.__appRan850 === true && typeof switchTab === 'function'", timeout=60000)
    page.evaluate("() => document.querySelector('#bottombar [data-section=\"inspo\"]').click()")
    page.wait_for_timeout(500)
    page.evaluate("() => document.querySelector('[data-ins-seg=\"dress\"]').click()")
    page.wait_for_selector("#dm-ai-q8735", timeout=10000)
    thread0 = page.evaluate("() => typeof askState === 'function' ? askState().thread.length : -1")

    # the box can be typed in and sent
    box = page.locator("#dm-ai-q8735")
    assert box.is_enabled(), "the Describe a look box is still switched off"
    box.tap()
    box.fill("navy linen, dinner in Capri")
    page.locator(".dm-ai-go8735").tap()
    page.wait_for_function("() => { const m = document.querySelector('.dm-ai-msg8735'); return m && !m.classList.contains('is-err') && m.textContent.length > 10; }", timeout=15000)
    assert len(asks) == 1, ("the look was not sent once", len(asks))
    assert asks[0]["query"] == "navy linen, dinner in Capri" and asks[0].get("mode") == "closet", ("Describe a look did not ask for a closet outfit", asks[0].get("mode"), asks[0]["query"])
    assert {c["id"] for c in asks[0]["closet"]} >= {"sh", "ch", "lf"}, "his closet was not sent with the look"
    s = {x["slot"]: x for x in page.evaluate(SLOTS)}
    assert s["top"]["name"] == "White Oxford Shirt" and s["top"]["mine"], s
    assert s["bottom"]["name"] == "Stone Cotton Chino" and s["bottom"]["mine"], s
    assert s["shoes"]["name"].startswith("Dark Brown Suede Penny Loafers") and s["shoes"]["mine"], s
    assert s["layer"]["name"] == "Navy Linen Blazer" and s["layer"]["mine"], s
    assert not any(x["isNew"] for x in s.values()), ("a Shop piece filled a slot", s)
    assert page.evaluate("() => typeof askState === 'function' ? askState().thread.length : -1") == thread0, "Describe a look added a turn to the Ask DONNA chat"

    # a failed answer says so and leaves the outfit as it was
    mode["status"] = 429
    page.locator("#dm-ai-q8735").fill("something for the pool")
    page.locator(".dm-ai-go8735").tap()
    page.wait_for_function("() => { const m = document.querySelector('.dm-ai-msg8735.is-err'); return m && m.textContent.length > 3; }", timeout=15000)
    after = {x["slot"]: x for x in page.evaluate(SLOTS)}
    assert after == s, ("a failed answer changed the outfit", after)
    msg = page.evaluate("() => document.querySelector('.dm-ai-msg8735').textContent")

    # the try-on note: a shirt over drawstring trousers is untucked, even under a blazer
    page.evaluate("() => document.querySelector('[data-dm-pick=\"bottom\"][data-dm-from=\"mine\"]').click()")
    page.wait_for_selector("#dm-sheet841:not([hidden]) [data-dm-choose]", timeout=10000)
    page.evaluate("() => [...document.querySelectorAll('#dm-sheet841 [data-dm-choose]')].find(x => x.textContent.indexOf('Drawstring') !== -1).click()")
    page.evaluate("() => document.querySelector('[data-dm-pick=\"layer\"][data-dm-from=\"mine\"]').click()")
    page.wait_for_selector("#dm-sheet841:not([hidden]) [data-dm-choose]", timeout=10000)
    page.evaluate("() => [...document.querySelectorAll('#dm-sheet841 [data-dm-choose]')].find(x => x.textContent.indexOf('Navy Linen Blazer') !== -1).click()")
    page.wait_for_timeout(200)
    page.evaluate("() => document.querySelector('[data-dm-go]').click()")
    for _ in range(40):
        if tryons:
            break
        page.wait_for_timeout(250)
    assert tryons, "no try-on request"
    top = [i for i in tryons[-1]["items"] if i.get("slot") == "top"][0]
    assert "untucked" in top.get("prompt", "").lower() and "tucked into" not in top.get("prompt", "").lower(), ("a shirt over drawstring trousers is drawn tucked", top.get("prompt"))
    assert not errors, errors
    ctx.close()
    return msg


with sync_playwright() as pw:
    for engine in (pw.chromium, pw.webkit):
        b = engine.launch()
        m = run(b)
        b.close()
print("Confirmed: Describe a look asks for a closet outfit and fills Top, Bottoms, Shoes and Jacket with his own pieces; "
      "a failed answer says \"%s\" and keeps the outfit; the Ask chat is untouched; a shirt over drawstring trousers is drawn untucked" % m)
