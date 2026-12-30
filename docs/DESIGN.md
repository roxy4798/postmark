# Lusi design system (v7, fundamental rebuild 2026-12-31)

Bos rejected OnMyWord as AI slop in every aspect. Deleted, not recoloured:
cobalt hero, agent console, departure board, drawer, clock countdown,
yellow decision button. Earlier rejected directions stay deleted: post-office
cream serif, ledger, dark app shell, seal warm paper.

## The idea

Lusi is Indonesian for the warp threads held taut on a loom. The loom is
the app. Each promise is one band of cloth. The band pattern is computed
from the sender's exact words with SHA-256, so changing one word changes
the cloth. Pull the gold thread across and each band knots shut as its
words verify. Held-back messages never enter the cloth; their threads are
snapped. Say the metaphor once, then never explain it again. No thread
puns in labels, no heritage copy.

Name checked 2026-12-31 by web search: no exact-name software product
found (LusiLearn is a different name). Rejected for collisions: Benang
(benang.io), Selvedge (agent decision memory), Taut (taut.id, taut.sh),
Anyam (two live products), Keptword, OnMyWord, Seglum, Duepost, Postmark.
Search check only, not a trademark clearance. Folder, repo and POSTMARK_*
env keep working names so the live Sprite deploy path does not break.

## Colour means one thing each

- Indigo warp shades: the cloth itself, state by density.
- Gold: verified exact words. Nothing else. Not buttons, not headlines.
- Madder: held back. Nothing else. Never a call to action.
- White ground first; dark theme is indigo-black with the same meanings.
- Late is weight and underline, not a red alarm.

## Type and layout

- No hero, no cards, no pills-as-badges, no sidebar, no eyebrow labels.
- Narrow index column (thread number, sender, due), exact words large in
  a grotesque, cloth band full width under each promise. Dense, worked.
- Condensed grotesque for index and state, mono only for ids, hashes,
  tension. Tabular numerals. No italic serif accent word anywhere.
- Detail opens inline under the band: source word for word, unanswered
  questions, why Lusi holds it, confidence, tension with reasons, sender
  record, actions. Drafts sit in a dashed outline; sender words are solid.

## Motion is causal

Bands weave in left to right once. The gold thread verifies in order.
Press scale. Nothing floats, shimmers, or loops. Reduced motion turns
state changes instant. Remotion-style frames in scripts/render_frames.py
render the weave-in and gold pull, byte-identical across runs.

## Strengthening, free and stdlib only

- Bilingual extraction: English and Indonesian commitment words, negation,
  tomorrow/besok, lusa, in N days/dalam N hari, weekday names both
  languages, month names both languages, end of week/month.
- Explainable: every promise carries why it was held and a confidence.
- Tension score with stated reasons, sender kept/late record.
- Run the proof: 14 checks on a fresh copy, board untouched.
- Morning digest, calendar .ics export, hash-checked proof pack anyone
  can re-verify, tamper rejected. PWA manifest, print stylesheet.

## Ten GitHub skills applied

Text-only under ~/workspace/custom-skills/, licences audited earlier,
no networked or credentialed script run, Rp0: hallmark, ux-writing,
bahasa-website, icon-draw (icon as logo: warp grid, one gold weft, same
in header and favicon), ui-ux-pro-max, xias-redesign guidance-only,
frontend-design Anthropic, ui-motion-craft, apple-design,
transitions-polish.

## Models put to work

Muse lead. Gemini gemini-3.5-flash-lite 200 and Groq openai/gpt-oss-120b
200 critiqued the loom concept; their shared warning, craft metaphor as
poetry, is why copy stays plain and gold/madder are rationed. OpenRouter
free 200 cost 0 returned empty content (reasoning consumed the budget),
not faked. Antigravity CLI headless was permission-blocked, no output.
Hermes has no local connector here. Junie passive, credit 0. Cloudflare
Workers AI token not stored.
