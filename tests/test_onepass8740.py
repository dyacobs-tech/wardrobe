"""See it on me draws the whole outfit in one pass (.87.40).

David, 11 Dec 2026, after trying Alta: "their avatar and dress me feature is ELITE - way better than mine", "JUST MAKE
DONNA BETTER LIKE ALTA", "especially wiht NEW for sale items"; asked whether to change the try-on worker: "YESSSSS".

The try-on worker used one FASHN pass per piece (top, jacket, trousers, shoes). In a side-by-side test on two outfits
with new Shop items, drawing the whole outfit in one pass (his avatar and every piece sent together) was twice as
sharp, kept his face, followed his tuck rule ("Untucked or WITH belt!!!!!!") and cost 2 credits instead of 6 to 8.

This runs the worker's own code (workers/tryon/worker.js) in the browser with a stand-in for FASHN and for its
storage; the real worker and FASHN are never called. It checks:
  * an outfit of up to 5 pieces is one request to FASHN, carrying the new avatar first and every piece after it;
  * the request names each piece, passes its note, and states his tuck rule;
  * the app is told there is one step, the day's limit counts one, and the finished picture is served as a PNG;
  * an outfit he tried before is drawn again the new way instead of showing its remembered old picture;
  * if the one-pass run fails three times, the outfit is drawn piece by piece as before; 6 pieces go piece by piece.
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/"
ROOT = Path(__file__).resolve().parent.parent
PNG = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
src = (ROOT / "src/app.html").read_text()
assert "about 40 seconds" in src and "about 20 seconds" not in src, "the wait message still promises 20 seconds"
# an outfit tried before the change must not come back as its old remembered picture
assert 'tryonHash("v2&" + items.map' in src, "the remembered try-on pictures are not versioned"

RUN = """async ({ base, PNG }) => {
  const m = await import(base + 'workers/tryon/worker.js');
  const kv = new Map(), meta = new Map();
  const KV = { get: async k => kv.has(k) ? kv.get(k) : null, put: async (k, v, o) => { kv.set(k, v); if (o && o.metadata) meta.set(k, o.metadata); }, delete: async k => { kv.delete(k); },
    getWithMetadata: async k => ({ value: kv.has(k) ? kv.get(k) : null, metadata: meta.get(k) || null }) };
  const K = 'a'.repeat(48);
  const h = [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(K)))].map(b => b.toString(16).padStart(2, '0')).join('');
  kv.set('key/' + h, 'ACCT'); kv.set('config:fashn_api_key', 'test-placeholder');
  const OLD = PNG.replace('image/png', 'image/jpeg'), NEW = PNG + '=';
  kv.set('template/default', OLD); kv.set('template2/default', NEW.replace(/=$/, ''));
  const calls = []; let agentFails = false, polls = 0;
  const real = globalThis.fetch;
  globalThis.fetch = async (url, init = {}) => {
    url = String(url); const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json' } });
    if (url.endsWith('/agent/images/run')) { calls.push({ kind: 'agent', body: JSON.parse(init.body) }); return J({ id: 'run' + calls.length, error: null }); }
    if (url.includes('/agent/status/')) { polls++; if (agentFails) return J({ status: 'failed', error: { name: 'NoImageGenerated' }, predictions: [] });
      return polls < 2 ? J({ status: 'processing' }) : J({ status: 'completed', predictions: [{ tool: 'generate-image', status: 'completed', results: [PNG], credits_used: 2 }], credits_used: 2 }); }
    if (url.endsWith('/run')) { calls.push({ kind: 'steps', body: JSON.parse(init.body) }); return J({ id: 'p' + calls.length }); }
    if (url.includes('/status/')) return J({ status: 'completed', output: [OLD] });
    throw new Error('the worker called something it should not: ' + url);
  };
  const env = { TRYON_KV: KV, SYNC_KV: KV, FASHN_MODE: 'balanced', FASHN_RESOLUTION: '1k', TRYON_CAP_PER_DAY: '100' };
  const H = { 'content-type': 'application/json', authorization: 'Bearer ' + K };
  const img = n => PNG.slice(0, -4) + 'AAAA'.slice(0, 4 - n) + '===='.slice(0, n);   // distinct tiny pictures
  const piece = (slot, name, prompt, i) => ({ slot, name, prompt, image: 'data:image/png;base64,' + btoa('piece-' + i + '-' + name) });
  const outfit = [piece('top', 'Loro Piana White Long-Sleeve Polo', 'Tucked into the trousers under the open blazer, with a leather belt through the belt loops', 1),
    piece('outer', 'Stoffa Flight Jacket Taupe Lamb Suede', '', 2), piece('bottom', 'Stone Chino', '', 3), piece('shoes', 'Dark Brown Suede Penny Loafers', '', 4)];
  const post = async items => { const r = await m.default.fetch(new Request('https://w.test/tryon', { method: 'POST', headers: H, body: JSON.stringify({ items }) }), env, {}); return { s: r.status, j: await r.json() }; };
  const poll = async id => (await (await m.default.fetch(new Request('https://w.test/tryon/' + id, { headers: H }), env, {})).json());
  const out = {};
  try {
    // 1. one pass
    const c = await post(outfit); out.create = c; out.firstCall = calls[0];
    out.cap = [...kv.entries()].filter(e => e[0].startsWith('cap/')).map(e => e[1]);
    let j = c.j; for (let i = 0; i < 6 && j.status === 'running'; i++) j = await poll(j.id);
    out.done = j; out.calls1 = calls.map(x => x.kind);
    const r = await m.default.fetch(new Request(j.resultUrl || 'https://w.test/r/none.jpg'), env, {}); out.result = { s: r.status, ct: r.headers.get('content-type') };
    out.newAvatar = kv.get('template2/default'); out.oldAvatar = OLD;
    // 2. the one-pass run keeps failing: piece by piece instead
    agentFails = true; calls.length = 0;
    const c2 = await post(outfit.slice(0, 2).concat([piece('bottom', 'Navy Chino', '', 5)])); let j2 = c2.j;
    for (let i = 0; i < 20 && j2.status === 'running'; i++) j2 = await poll(j2.id);
    out.fallback = { first: c2.j.engine, last: j2.engine, status: j2.status, kinds: calls.map(x => x.kind), models: calls.filter(x => x.kind === 'steps').map(x => x.body.model_name), person: (calls.filter(x => x.kind === 'steps')[0] || { body: { inputs: {} } }).body.inputs.model_image };
    // 3. six pieces: piece by piece
    agentFails = false; calls.length = 0;
    const six = outfit.concat([piece('under', 'White Tee', '', 6), piece('accessory', 'Brown Belt', '', 7)]);
    const c3 = await post(six); out.six = { engine: c3.j.engine, steps: c3.j.steps, kind: calls[0] && calls[0].kind };
  } finally { globalThis.fetch = real; }
  return out;
}"""


def run(browser):
    ctx = browser.new_context(service_workers="block")
    ctx.route("**/*", lambda r: r.fulfill(status=200, content_type="text/html", body="<!doctype html><title>t</title>") if r.request.url.endswith("__blank8740")
              else (r.continue_() if r.request.url.startswith(URL) and r.request.method == "GET" else r.abort()))
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(URL + "__blank8740")
    o = page.evaluate(RUN, {"base": URL, "PNG": PNG})
    c, first = o["create"], o["firstCall"]
    assert c["s"] == 202 and c["j"]["engine"] == "agent" and c["j"]["steps"] == 1, ("the outfit was not started as one pass", c)
    assert first["kind"] == "agent" and o["calls1"] == ["agent"], ("more than one request went to FASHN", o["calls1"])
    b = first["body"]
    assert len(b["images"]) == 5 and b["images"][0] == o["newAvatar"] and b["images"][0] != o["oldAvatar"], "the new avatar is not the first picture sent"
    assert b["resolution"] == "2k" and b["aspect_ratio"] == "9:16" and b["return_base64"] is True, b.keys()
    p = b["prompt"]
    for want in ("Loro Piana White Long-Sleeve Polo", "Stoffa Flight Jacket Taupe Lamb Suede", "Stone Chino", "Dark Brown Suede Penny Loafers",
                 "with a leather belt through the belt loops", "worn untucked", "leather belt that matches the shoes", "never that person's face"):
        assert want in p, ("the request to FASHN is missing: " + want, p)
    assert o["cap"] == ["1"], ("one outfit should count once against the day's limit", o["cap"])
    assert o["done"]["status"] == "done" and o["done"]["steps"] == 1 and o["done"]["resultUrl"], o["done"]
    assert o["result"] == {"s": 200, "ct": "image/png"}, ("the finished picture is not served as a PNG", o["result"])
    f = o["fallback"]
    assert f["first"] == "agent" and f["last"] == "steps" and f["status"] == "done", ("a failing one-pass run did not fall back to piece by piece", f)
    assert f["kinds"].count("agent") == 3 and f["kinds"].count("steps") == 3 and set(f["models"]) == {"tryon-max"}, f
    assert f["person"] == o["oldAvatar"], "the fallback should start from the avatar it always used"
    assert o["six"] == {"engine": "steps", "steps": 6, "kind": "steps"}, ("six pieces should go piece by piece", o["six"])
    assert not errors, errors
    ctx.close()


with sync_playwright() as pw:
    for engine in (pw.chromium, pw.webkit):
        b = engine.launch()
        run(b)
        b.close()
print("Confirmed: an outfit of 4 pieces is one request to FASHN with the new avatar first, names every piece, passes its tuck note and his tuck rule; "
      "it counts once against the day's limit and comes back as a PNG; three failed one-pass runs fall back to piece by piece; six pieces go piece by piece")
