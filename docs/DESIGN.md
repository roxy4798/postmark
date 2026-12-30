# Duepost — design system (overhaul 2026-12-30)

## Why the rename
"Postmark" is a famous transactional-email product; the name could never be
owned and confused the story. **Duepost** says the job in one word: post that
carries a due date. Checked 2026-12-30 by web search: no exact-name software
product found (nearest is "dopost", a social scheduler — different name, field).
Folder, repo, and `POSTMARK_*` env vars keep the old name for deploy
compatibility; everything a human reads says Duepost.

Tagline: **Every promise, postmarked.**

## References (adapted, never copied)
- **Swiss Post / Swiss Post Sans** (Swiss Typefaces, 3+ years): restraint,
  tabular numerals by default so columns line up, warmth without decoration.
  → tabular figures everywhere, figures on rulers, no ornament without a job.
- **Vignelli Canon**: one grid, flush-left, rulers instead of boxes, colour as
  identifier, few type sizes, discipline over novelty.
  → sorting-desk grid with ruled columns, colour means state only.
- **Physical post**: perforated stamp, cancellation circle + waves, airmail
  edge, postal forms with numbers, ledger lines, pigeonholes, index cards.
  → logo is a perforated stamp ("D."), header carries a real cancellation
  mark with today's date, counter forms are numbered DP-2…DP-5.
- **Linear Triage**: one inbox, unreviewed kept separate, few clear exits.
- **Tipstat Memory Hack winner / Agent-Native grand prize**: exact words kept,
  human makes the important call, forget one sentence.
- Rejected: generic dashboard cards, gradients, glow, glass, emoji icons,
  rounded-everything SaaS, black/lime (that is SecondYes, a different product).

## Identity
- Logo: perforated stamp, ink-blue border, serif "D" with stamp-red full stop,
  "DUEPOST" in spaced capitals under it. Same mark in favicon and header.
- Colour as identifier only: **stamp red = overdue/held**, **ink blue = due /
  connector**, **pencil = waiting/keepsake**. Paper cream, sheet ivory, ink navy.
  Dark mode is the same office at night (navy paper, cream ink), via
  `prefers-color-scheme`, no toggle state to go stale.
- Typography, three voices, system fonts only (Rp0, no webfont, instant):
  serif (Iowan/Palatino/Georgia) = the letters themselves and figures;
  condensed grotesque (Avenir Next Condensed/Arial Narrow) = form labels,
  buttons, pile headings, always spaced capitals; mono = dates, ids, metadata.
  Sans body for explanation. Hierarchy by size, weight, and rulers — not colour.

## Layout
Masthead as a postal form header (form number, office, date), cancellation
mark stamped at an angle, ledger of six figures on rulers, then the sorting
desk: index cards | letter sheet (red margin rule, denomination stamp showing
promise count) | pigeonhole piles with a due-line timeline (pins + TODAY rule).
Counter forms below, numbered. Columns are separated by rules, not floating
cards; shadows only under the letter sheet and the selected card.

## Motion (purpose, not decoration)
- Cancellation mark **stamps in** on load: falls at -7°, overshoots, settles
  at -4.3° in 0.45s — the one moment of theatre, and it says "postmarked".
- Result panel slides in; buttons press; cards nudge on hover. Nothing loops.
- `prefers-reduced-motion` disables all of it.
- Remotion/Frame: no dependency is installed (Rp0). The same choreography is
  a pure function of frame number in `scripts/render_frames.py` — 14 frames at
  30fps, byte-identical every run, ready to encode for a demo video.

## UX details
- Exact distances everywhere: "3 days late", "due today", "in 5 days" — never
  a bare ISO date alone. Due-line shows the whole week at a glance.
- Index filter, `j`/`k` keyboard walk, skip link, `aria-current` on the open
  letter, live region for results, copy-draft button, buttons disable while
  working, preview-before-post, honest not-connected connector proof.
- Touch targets ≥48px, focus ring always visible, contrast checked in tests
  of the palette pairs used for text.

## Technical
Python stdlib only, one page, inline CSS/JS, no images, no webfonts, no
model calls. Security headers + CSP, cross-origin posts refused, optional
owner key, hash-chained log, JSON state on the Sprite disk.
