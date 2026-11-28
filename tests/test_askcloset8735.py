"""Ask DONNA suggests outfits from his own closet (.87.35).

David, 28 Nov 2026: "Can I setup ask Donna to be able to make suggestions within my wardrobe?" Ask could not: the
try-on worker told the AI to recommend Shop products in every answer. He chose "Change the worker": the worker's
/ask takes mode "closet", and then builds one outfit from his pieces only, with nothing to buy.

Ask DONNA has a switch, "From my closet" | "Shop". From my closet is the default and is remembered on the phone.
A closet answer shows his pieces and "See it on me", which opens Dress me with them. Shop is Ask as before.
Follow-ups keep the context of their own mode only. The worker is never called: a local mock answers.
"""
import json
import sys

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/"
MOCK = URL.rstrip("/") + "/__mock_tryon8735a"
PHOTO = "assets/photos/2f6757ee2dbc.jpg"
CLOSET = [
    {"id": "sh", "name": "White Linen Shirt", "category": "Shirts", "colourName": "White", "colourHex": "#f7f5ef", "photo": PHOTO},
    {"id": "ch", "name": "Stone Cotton Chino", "category": "Trousers", "colourName": "Stone", "colourHex": "#c9b896", "photo": PHOTO},
    {"id": "lf", "name": "Dark Brown Suede Penny Loafers", "category": "Shoes", "colourName": "Dark brown", "colourHex": "#4a2e1f", "photo": PHOTO},
    {"id": "bz", "name": "Navy Linen Blazer", "category": "Blazers", "colourName": "Navy", "colourHex": "#1f2a44", "photo": PHOTO},
]


def run(engine):
    browser = engine.launch()
    ctx = browser.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True, service_workers="block")
    bodies = []

    def route(r):
        u = r.request.url
        if u.startswith(MOCK + "/ask") and r.request.method == "POST":
            b = json.loads(r.request.post_data or "{}")
            bodies.append(b)
            if b.get("mode") == "closet":
                ans = {"answer": "CLOSET ANSWER: your white linen shirt, stone chinos and suede loafers, with the navy blazer.", "picks": [],
                       "outfit": {"ownedIds": ["sh", "ch", "lf", "bz"], "skuIds": []}, "meta": {"mode": "closet"}}
            else:
                ans = {"answer": "SHOP ANSWER", "picks": [], "meta": {"fallback": False}}
            return r.fulfill(status=200, content_type="application/json", body=json.dumps(ans))
        if u.startswith(MOCK):
            return r.fulfill(status=200, content_type="application/json", body="{}")
        if u.startswith(URL) and r.request.method == "GET":
            return r.continue_()
        return r.abort()

    ctx.route("**/*", route)
    ctx.add_init_script("if (!sessionStorage.getItem('ac8735')) { sessionStorage.setItem('ac8735', '1'); localStorage.setItem('wardrobe.items', %s); localStorage.removeItem('wardrobe.ask.mode8735'); }"
                        "localStorage.setItem('wardrobe.tryonurl', %s);" % (json.dumps(json.dumps(CLOSET)), json.dumps(MOCK)))
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))

    def open_ask():
        page.goto(URL, wait_until="domcontentloaded")
        page.wait_for_function("() => typeof window.editShow === 'function' && typeof window.askState === 'function'", timeout=60000)
        page.wait_for_timeout(1000)
        page.locator("#tab-find").first.tap()
        page.wait_for_timeout(600)
        page.evaluate("() => { SY.key = 'a'.repeat(48); }")
        page.locator("#edit-tab-askdonna").tap()
        page.wait_for_selector("[data-ask-mode8735]", timeout=10000)
        page.wait_for_timeout(300)

    def pressed():
        return page.evaluate("() => [...document.querySelectorAll('[data-ask-mode8735]')].filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.getAttribute('data-ask-mode8735'))")

    def send(q, marker):
        n = len(bodies)
        page.locator("#ask-q").fill(q)
        page.locator("#ask-send").tap()
        page.wait_for_function("m => document.getElementById('ask-thread').innerText.includes(m)", arg=marker, timeout=15000)
        assert len(bodies) == n + 1, (engine.name, "not sent once")
        return bodies[-1]

    open_ask()
    assert pressed() == ["closet"], (engine.name, "From my closet is not the default", pressed())
    sugs = page.evaluate("() => [...document.querySelectorAll('#ask-sugs [data-ask-sug]')].map(b => b.textContent)")
    assert sugs and not any("$" in x for x in sugs), (engine.name, "closet mode offers shopping suggestions", sugs)
    b1 = send("Dinner in Capri", "CLOSET ANSWER")
    assert b1.get("mode") == "closet" and "Budget" not in b1["query"], (engine.name, b1.get("mode"), b1["query"])
    shown = page.evaluate("() => [...document.querySelectorAll('#ask-thread .ask-cl-piece8735')].map(b => b.textContent)")
    assert shown == ["White Linen Shirt", "Stone Cotton Chino", "Dark Brown Suede Penny Loafers", "Navy Linen Blazer"], (engine.name, shown)
    assert not page.locator("#ask-thread .ask-card").count(), (engine.name, "a Shop card in a closet answer")

    # Shop is Ask as before, and its follow-up carries only Shop context
    page.locator("[data-ask-mode8735='shop']").tap()
    page.wait_for_timeout(200)
    assert pressed() == ["shop"], pressed()
    b2 = send("Quieter white sneakers", "SHOP ANSWER")
    assert "mode" not in b2 and "Dinner in Capri" not in json.dumps(b2.get("history")), (engine.name, "the Shop question carried closet mode or context", b2.get("mode"), b2.get("history"))

    # back to the closet: its follow-up keeps the closet chat's context
    page.locator("[data-ask-mode8735='closet']").tap()
    b3 = send("Make it more casual", "CLOSET ANSWER")
    h3 = json.dumps(b3.get("history"))
    assert b3.get("mode") == "closet" and "Dinner in Capri" in h3 and "sneakers" not in h3, (engine.name, h3)

    # See it on me opens Dress me with his pieces
    page.locator("#ask-thread [data-ask-dress8735]").last.tap()
    page.wait_for_selector("#ins-dress841 [data-dm-slot]", timeout=10000)
    slots = page.evaluate("() => [...document.querySelectorAll('#ins-dress841 [data-dm-slot]')].map(s => s.querySelector('.dm-cur841 span:last-child').textContent)")
    assert slots[0] == "White Linen Shirt" and slots[1] == "Stone Cotton Chino" and slots[3] == "Navy Linen Blazer", (engine.name, slots)

    # the choice is remembered on this phone
    page.evaluate("() => window.askMode8735('shop')")
    open_ask()
    assert pressed() == ["shop"], (engine.name, "the Ask mode was not remembered", pressed())
    assert not errors, errors
    browser.close()


with sync_playwright() as pw:
    for engine in (pw.chromium, pw.webkit):
        run(engine)
print("Confirmed: Ask DONNA opens on From my closet, sends mode closet, shows his four pieces with See it on me (opens Dress me with them); "
      "Shop is Ask as before; each mode keeps its own follow-up context; the choice is remembered")
