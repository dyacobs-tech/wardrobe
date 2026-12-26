# DONNA queue

David, 22 Nov 2026: "I need more updates on what is in queue or outstanding to
be completed things are getting lost". This is the one list. Every chat keeps
it current and every reply to David ends with the short version of it.
`docs/handover.md` has the detail and his exact words for each item.

Last updated: 26 Dec 2026, about 19:45 UTC, by a Claude session that changed no app code.

How this update was made: from the list of commits on `main`, the code at `.87.40`, and the nightly audit's report
of 26 Dec. Lines marked **(audit)** were found by the nightly audit using David's closet; this session did not
reproduce them. This session could not build or test the app (`tinycss2` and Python Playwright are not installed in
it), so nothing here is a code change.

## Live now

Build `.87.40`, live since 11 Dec 2026. `preview` is the same commit, so nothing is waiting to be promoted. The app
has not changed since.

## Open: engineering and outfit rules

| What | State |
|---|---|
| Liked freezes for about 4 seconds on every tap **(audit)** | Not reproduced with the sample closet (`tests/fixture_closet_live.json`) and 24 made-up liked looks: 13 ms. It needs his real closet and liked looks to find the cause. |
| 35 Outfits cards show a broken picture, 28 of them missing files, mostly Pool / Beach; The Edit > Icons at Pool / Beach shows 24 broken of 50 **(audit)** | Not started. |
| 13 wide-leg rule breaks in Outfits: the Pool House, Isaia and striped trousers with polos and shirts. Home deals none **(audit)** | Not started. |
| Shop > Build offers swim trunks as a Layer and tote bags as a Top **(audit)** | Not started. |
| The Edit: Back from an icon's page lands on Home; Formal and Black Tie show empty grey cards **(audit)** | Not started. |
| The Calendar day sheet asks for a missing picture each time it opens **(audit)** | Not started. Nothing looks broken on screen. |
| The closet outfit dealer does not read his liked palettes (`docs/handover.md`, item 15) | Still true at `.87.40`: the dealer's scoring has no palette term. Waiting on David: which palettes count as approved, and how strongly they should steer. |
| The in-page "newer build" check (`checkBuild`) never fires | Still true at `.87.40`: it reads the first 2 KB of `index.html` and the build tag sits about 10 KB in. Updates reach the phone through the service worker. If the check were made to fire as written it would reload before the new shell is cached, so the choice is to remove it or leave it. No change made. |
| The hardened sync server | Written, not deployed. Needs David's yes in the chat that deploys it, and a backup of the live script first (`worker/README.md`). |
| `test_gotos843` and `test_photos787` pass again **(audit)** | They can leave `tests/quarantine.json` once that is confirmed on CI. |

## Open: design and layout (Grok's since 24 Nov, see `docs/grok-handover.md`)

- Home jumps on 13 of 96 looks, mostly Formal: the picture shrinks, he stands 18 px higher, the title moves and on
  ten Formal looks wraps onto two lines **(audit)**.
- Dark mode Home is unreadable: cream text on a cream page **(audit)**.
- Shop > Build runs off the right edge on some tops and shoes **(audit)**.
- The Edit: the + button covers Filters on "All new" **(audit)**.
- Tapping the Closet search box hides the Clothing, Accessories and Shoes buttons until a tap elsewhere **(audit)**.
- The `.86.93` redesign on `claude/keen-albattani-2m0tbq` is still unreleased.
- The quarantined design specs `test_design72` and `test_fix74` still describe older designs.

## Open: pictures

- 11 Formal pictures have a tucked shirt and no belt; belt and shoes do not match in 7 outfit pictures; 9 tees stop
  at the waistband; in Inspo ten tees are drawn tucked, `cx-062` wears the wrong shoes and `cx-009` and `cx-020`
  wear brown belts with black loafers; the burgundy blazer is drawn with two buttons where his photo shows one
  **(audit)**. The audit's report page lists the file names.
- Sunglasses: the dealer gives about a third of outfits one accessory, and sunglasses or a hat can be that
  accessory only at Pool / Beach and Daytime (in the code since `.86.43`). They are not drawn in the pictures: 22
  looks list a pair the picture does not show **(audit)**.
- FASHN credits: 51 **(audit)**.

## Waiting on David

1. The audit's nine rule questions (black Balenciaga and mid-brown Belgians at Formal, whether belt-matches-shoes
   covers suede and sneakers, tee hem length, and the rest), and: should sunglasses be drawn, or left off the list?
2. The ten renders from his Drive folder that could not be matched to a closet piece (`trousers-01, -09, -10, -11`
   and `trousers-25` to `-30`), and whether to add the grey Theory tee (`tees-14`). As of the 22 Nov notes; not
   re-checked since.
3. Which palettes are "approved" for the outfit dealer.
4. A yes or no on deploying the hardened sync server.
5. Who builds what from here, and whether a fix goes live as soon as its tests pass ("Always", 22 Nov) or waits
   for his OK each time.

## The list of 21-22 Nov (`docs/handover.md`, section 3): where each item went

Checked against the commit subjects on `main`. Not re-tested on a phone by this session.

| # | Item | Outcome |
|---|---|---|
| 1-3 | Liked colour bands, thumbs off centre, slow Go-to's | Fixed, `.86.49` |
| 4 | Flicker on open | Fixed, `.86.50`; no flicker between looks, `.87.33` |
| 5 | Studio renders from Drive | 76 of 89 in (22 Nov); ten held for David, see above |
| 6 | "Shirts ALWAYS tucked under a blazer" | `.86.67` |
| 7 | Type and Brand dropdowns in Dress me | `.86.70` |
| 8 | Changing a piece in Dress me went back a page | `.86.70` |
| 9 | "Put it on me" not loading | `.86.70`; "See it on me" draws in one pass, `.87.40` |
| 10 | "Ask Vesper" | "Ask DONNA", `.86.68`; its own tab `.86.82`; suggests from his closet `.87.35` |
| 11 | Icon weights add to 100 | `.86.67` |
| 12 | "Add to Looks", not lookbook, and it appears in Liked | `.86.67` |
| 13 | Shop the look and Add to Looks buttons | `.86.69` |
| 14 | The old Ideas page | Retired, `.86.69` |
| 15 | Approved palettes in the outfit dealer | Open, see above |
| 16 | Shoes drawn wrong | `.86.72` to `.86.85` |
| 17 | "Where are the belts?" | Belt rules and pictures, `.86.76`, `.87.03`, `.87.09` |
| 18 | Formal outfits, ties, sunglasses | Formal and ties `.86.51` to `.87.24`; sunglasses open, see above |
| 19 | The light blue 517s' crease | `.86.71`, `.86.72` |
| 20 | A linen jacket is a light layer | `.86.71` |
| - | "What are these old selfies!!!!" | Mirror photos of him are no longer shown and were removed from the current files, `.87.39` (11 Dec) |

Everything below this line was written on 23 Nov 2026 and is history.

---

Last updated: 23 Nov 2026, about 05:42 UTC.

## Live now

Build `.86.77` (live since 05:41 UTC, 23 Nov; .86.76 went live at 05:09).

## In progress

| # | What | State |
|---|---|---|
| 3 | Tees that hang too long (about 60 pictures) | Needs about 120 FASHN credits; 18 left. Waiting for a top-up. |
| 4 | More SKUs in Shop | Blocked: this cloud environment's network does not reach the brand stores. Needs David to approve adding the store hosts. |
| 5 | Claude / ChatGPT / Meta Muse assistant | Waiting for David's API keys in Cloudflare and "yes, deploy the assistant". |
| 6 | Nightly 12am audit | Scheduled (fresh session each night). It has no GitHub tools, so it reports rather than publishes. |

## Went live in .86.75

- Home: his height and the name text no longer move as he swipes.
- Ask DONNA button removed (it did not work).
- Closet: filter by brand or colour; search matches brand and colour words.

## Went live in .86.76-.86.77

- Tucked shirts on trousers with belt loops wear their matched belt (73 pictures); tees hang untucked.
- Zanieri seersucker: no belt loops, extended waist tab with a hidden clasp.
- Purple/burgundy-and-white striped trousers: never tucked, never belted.
- Only the Brunello blue-and-white stripe linen shirt goes under a blazer or suit (no yellow linen).

## Went live in .86.72-.86.74

- He stands the same height on the same floor line in every picture, on every screen.
- Every shoe in a picture is one of his real pairs, drawn from that shoe's photo (65 loafer looks, 27 Formal, 52 Inspo ideas); understated shoes first.
- Swim: tees, linen button-downs or the white Alex Mill pocket polo only.
- Lighter under darker; white or cream only under the cream blazer ("No / White or monochrome under cream").
- Formal loafers: dark brown Baudoin & Lange, Belgians, Balenciaga.
- 517s: straight centre crease. Burgundy striped trousers: wide-leg.
- Four Inspo ideas no longer show a belt over a closed jacket or a cropped blazer.

## Next

1. Put it on me: one live attempt; the message shown says which case it is.
2. Fix bad Home renders and the wrong picture opening on tap (older item).
3. Redraw the seersucker overshirt look that was removed in .86.76.

Sleeve and tee length reference (David, 23 Nov: "THIS IS THE CORRECT LENGTH"): assets/onbody/ceb95c9eb9dca42f.webp,
Giorgio Armani white tee: fitted sleeves at mid upper arm, hem just below the waistband. Short-sleeve tees and polos
match it; the two Missoni zig-zag polos are elbow length by design. The drawing model makes tees boxy; do not
shorten a tee by trimming its product photo (that made them boxier).

Lessons (23 Nov): plan outfits from the app's `wardrobeItems` (built-in `seed-` pieces live only there);
never draw a shoe from a text description, use the shoe's own photo with `tryon-max`; a belt is never
drawn over a closed jacket.

## Done 22 Nov (most recent first)

- Tonight's hibachi look logged (Fliks yellow graphic tee, new Redvanly cream
  shorts, Vans checkerboard); Armani tee renamed Giorgio Armani Dark Navy Tee
  and its pictures recoloured; 3 Home pictures redrawn.

- Rust tee recoloured and renamed in the closet: Fedeli Milk Chocolate Tee
  (#8a5a3c), backup taken first, only that record changed.

- Today's two looks logged; Uniqlo white linen shirt, Uniqlo dark blue
  chambray linen shirt, Kiton seashell trunks and 16 trunks from Drive added;
  yesterday's look moved from the Aspesi to the Uniqlo chambray.
- Isaia navy and white trousers redrawn wide-leg (closet and 8 outfits).
- Inspo page in The Edit (60 concepts on his avatar); Mine on icon pages.
- With mine shows outfits on his avatar; Looks fast; swim rule; Formal with
  blazer, shirt, tie and chinos; Palettes page; no flicker; Liked without
  colour bands; centred thumbs; fast Go-to's.
