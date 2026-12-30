# References — research mapped to design (no code/design copied)
Checked 2026-12-30 via web search of official/primary pages. Note: Bos asked
for checks in Bos's own browser; this lane cannot drive that browser, so the
parent agent should re-verify in Bos's browser before any deploy/submit.

- Official Fly Hack-mas — https://fly.io/hackmas/ : personal agent lives on a
  Sprite, at least one Sprites connector, key stays off the Sprite; Grand
  $2,500, Second $1,500, Ugliest Sweater $1,000, Box partner $1,500; submit
  code + demo + a sentence or two, post tagging @flydotio, before midnight
  PST 1 Jan 2027 (= 2 Jan 14.59 WIB); winners emailed 4–7 Jan.
- Official Sprites connectors — https://docs.fly.io/sprites/concepts/connectors :
  credential stored in the org, deny-by-default policy, gateway URL
  sprite.internal (Sprites 2) / api.sprites.dev (Sprites 1), no Authorization
  header, token never returned, gateway calls only from inside a Sprite.
  → connector.py sends no Authorization, honest not-connected locally,
  mock-gateway test asserts header absence.
- Tipstat Memory Hack 2026 winner (Avinash PR) —
  https://tipstat.com/hackathon/memory-hack-2026/ : Python stdlib + SQLite,
  every message kept word for word, fact version chains, no model calls for
  app state. Runner-up: "forget" cuts just the one sentence.
  → Duepost keeps exact letter words, deterministic parsing, forget removes
  only matching sentences, Rp0 stdlib, no model needed.
- Builder × Agent-Native grand prize pattern (Muscle Memory / Verbatim):
  AI takes grunt work, important calls stay human, exact words not paraphrase.
  → Duepost drafts, human sends; promises quoted exact, never summarised.
- Big live product adapted, not copied: Linear Triage —
  https://linear.app/docs/triage-manage-unplanned-work : one inbox for work
  arriving from outside, unreviewed work kept separate, few clear exits.
  → one desk, overdue/due/waiting piles, quarantine drawer separate.
- Physical post: postmark = provenance + date stamp, airmail stripes, stamp,
  ledger line. Visual deliberately opposite of SecondYes/Open Agentic:
  cream paper, ink navy, stamp red, serif + typewriter, sorting-desk layout
  (index rail, letter sheet, piles, bottom strip) — no black/lime cards,
  no JSON output shown to the user, no generic dashboard.
- Rejected here: approval/payment patterns (Mercury/Ramp/SecondYes).
  Duepost never approves or pays; it remembers promises and drafts.
