# wardrobe-tryon (deployed source, read-only copy)

The Cloudflare Worker behind Ask, photo identify and try-on
(`https://wardrobe-tryon.dyacobs.workers.dev`). Until Nov 19 2026 its source
lived only on Cloudflare; this folder is a verbatim copy of the deployed
script, fetched read-only through the Cloudflare API.

- Deployed 2026-11-23 ~15:10 UTC (David: "yes deploy the assistant"): Ask tries OpenAI first when a real
  OpenAI key (starts `sk-`) is saved as a secret; otherwise Workers AI as before. `GET /ask/ping` reports
  whether the key works and which model answered (no key values, 30 a day). Backup of the previous script
  (etag `939ddd1c…9089`) was taken before deploying; it is the previous version of this file in git.
- Deployed 2026-12-11 20:15 UTC (David, asked whether to change this worker for a better try-on: "YESSSSS"):
  `/tryon` draws the whole outfit in one pass with FASHN Agent Images (`fashnAgentSubmit`, `advanceAgent`,
  `agentPrompt`): his avatar and up to 5 pieces together, 2k, about 40 seconds, 2 credits. The piece-by-piece
  Try-On Max path is kept as the fallback (more than 5 pieces, or the one-pass run fails three times), and a
  plain-text var `TRYON_ENGINE=steps` switches back to it. The one-pass avatar is a new KV value,
  `template2/default` in `TRYON_KV` (his cream high-res avatar); `template/default` (the old grey one) is
  untouched and still used by the fallback. `/r/<id>.jpg` now serves the stored type (one-pass results are PNG).
  Code-only deploy; bindings checked after. New etag `36b02e85…e496`; backup of the previous script (etag
  `974441e6…84be`) taken first, identical to the previous version of this file in git.
- Deployed 2026-11-28 18:52 UTC (David, asked how Ask could suggest from his wardrobe: "Change the worker"): `/ask`
  with `"mode": "closet"` builds one outfit from his closet only (`askCloset`, `SCHEMA_CLOSET`); nothing from The
  Edit is offered. Without `mode` Ask is unchanged. Deployed with `PUT .../workers/scripts/wardrobe-tryon/content`,
  which replaces the code only and keeps every binding and secret (checked after deploy). New etag `974441e6…84be`.
  Backup of the previous script (etag `2f945cb2…27f9`) was taken first; it is the previous version of this file in git.
- The Ask catalog in `TRYON_KV` (`catalog:v1`) was refreshed to the 1,987-product Edit catalog (was 250).
- Compatibility date: 2025-06-01, module worker, `fetch` handler only

Bindings (names only; no values are stored here):

| Binding | Type |
|---|---|
| `AI` | Workers AI |
| `SYNC_KV`, `TRYON_KV` | KV namespaces |
| `ASK_CAP_PER_DAY`, `IDENTIFY_CAP_PER_DAY`, `TRYON_CAP_PER_DAY`, `FASHN_MODE`, `FASHN_RESOLUTION` | plain-text vars |
| `key_BE3gX1OPxUqH6jDL` (secret), `apikey_01D4TB6uBd1x13y3rvuqqSez` (plain text) | added by David 23 Nov for the assistant; read by `openaiKey()` only if the value is an `sk-` key |

The FASHN API key is read at runtime from `env.FASHN_API_KEY` or, failing
that, from `TRYON_KV` (see `fashnKey()`); it is not in this repo.

Deploy only through the Cloudflare MCP `execute` tool, with a backup of the
current script first (standing rule). This copy is not wired to any deploy
command. If the deployed script changes, refresh this copy and its etag.
