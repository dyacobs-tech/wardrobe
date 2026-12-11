"""Mirror photos of David are never shown, and none are left in the current files (.87.39).

David (10 Dec 2026), asked about the mirror photos of him still on screen in
Calendar → today → "Liked & queued" and in two Liked looks: "Just remove them",
then "Don't delete permanent" (take them out of the current files, keep the
repository history as it is).

The From wardrobe renders (assets/wardrobe-look-*.jpg) and the swap renders
(assets/lazy/*.jpg) are mirror photos. They now count as camera selfies, so a
look that carries one shows its studio picture or a piece photo instead, the
same as the .80.6 selfies. The five files the 10 Dec audit saw on screen are
removed from the current files.
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/"
ROOT = Path(__file__).resolve().parent.parent
GONE = [
    "assets/wardrobe-look-zanone-navy-vest-watch.jpg",
    "assets/wardrobe-look-cucinelli-white-tee-watch.jpg",
    "assets/wardrobe-look-merz-olive-watch.jpg",
    "assets/lazy/06e12a67b118709f.jpg",
    "assets/lazy/ba723923a4e4df7c.jpg",
]
MIRROR = r"(?:^|/)assets/(?:wardrobe-look-[a-z0-9-]+|lazy/[0-9a-f]+)\.jpe?g"

for f in GONE:
    assert not (ROOT / f).exists(), "still in the repository: " + f
# David (10 Dec 2026), asked about the other 149 mirror photos in the current files: "Sure"
left = sorted(str(p.relative_to(ROOT)) for p in list((ROOT / "assets").glob("wardrobe-look-*.jp*g")) + list((ROOT / "assets" / "lazy").glob("*.jp*g")))
assert not left, "mirror photos still in the current files: %s" % left[:5]


def run(browser):
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True,
                              has_touch=True, service_workers="block")
    ctx.route("**/*", lambda route: route.continue_() if route.request.url.startswith(URL)
              and route.request.method == "GET" else route.abort())
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(URL, wait_until="domcontentloaded")
    page.locator("#section-ideas").tap()
    page.wait_for_function("() => typeof fwRenderSrc === 'function' && typeof lookImg === 'function'", timeout=30000)
    got = page.evaluate("""src => {
      const mirror = new RegExp(src, "i");
      const looks = [
        { id: 't-vest', title: 'Navy Vest & Stone Trousers', fwRender: 'assets/wardrobe-look-zanone-navy-vest.jpg',
          fwPieces: [{ id: 'seed-zanone-navy-vest', name: 'Zanone Navy Knit Vest', category: 'Vests', photo: 'assets/photos/0c5f2f5596ea.jpg' }] },
        { id: 't-tee', title: 'White Tee & Cream Trousers', fwRender: 'assets/wardrobe-look-cucinelli-white-tee-watch.jpg',
          fwPieces: [{ id: 'seed-cucinelli-white-tee', name: 'White Tee', category: 'Tees', photo: 'assets/icon-192.png' }] },
        { id: 't-swap', title: 'Swapped', swapComboId: '06e12a67b118709f', swapPieces: {}, swapPhoto: 'assets/lazy/06e12a67b118709f.jpg',
          img: 'assets/lazy/06e12a67b118709f.jpg', fwPieces: [{ id: 'x', name: 'Tee', category: 'Tees', photo: 'assets/icon-192.png' }] }
      ];
      const out = [];
      looks.forEach(l => {
        out.push(['lookImg ' + l.id, lookImg(l) || '']);
        if (l.fwRender) out.push(['fwRenderSrc ' + l.id, fwRenderSrc(l) || '']);
        if (typeof swapDisplayPhoto === 'function') out.push(['swapDisplayPhoto ' + l.id, swapDisplayPhoto(l) || '']);
        out.push(['displayLookImg ' + l.id, displayLookImg(l, l.swapPhoto || l.fwRender) || '']);
      });
      const selfie = ['assets/wardrobe-look-acne-tee.jpg', 'assets/lazy/ba723923a4e4df7c.jpg?r=2'].map(isCameraSelfieImg);
      const notSelfie = ['assets/photos/0c5f2f5596ea.jpg', 'assets/onbody-hires/card/x.webp'].map(isCameraSelfieImg);
      const onPage = [...document.querySelectorAll('img')].map(i => i.getAttribute('src') || '').filter(s => mirror.test(s));
      return { shown: out.filter(([k, v]) => mirror.test(v)), all: out, selfie, notSelfie, onPage };
    }""", MIRROR)
    assert got["selfie"] == [True, True], got
    assert got["notSelfie"] == [False, False], got
    assert not got["shown"], got
    assert not got["onPage"], got
    assert not errors, errors
    print("Confirmed no mirror photo is shown: %d picture lookups for looks carrying one all gave a studio or piece picture; %d mirror files gone"
          % (len(got["all"]), len(GONE)))
    ctx.close()


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    run(browser)
    browser.close()
