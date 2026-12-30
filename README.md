# Lusi. Warp threads, held taut.

By Nexo Roxy. Demo: https://postmark-cas2s.sprites.app ·
Code: https://github.com/roxy4798/postmark

A personal agent for Fly.io Hack-mas that lives on a Sprite. Every promise
in your GitHub issues and letters becomes one band of cloth, patterned from
the sender's exact words by SHA-256, so changing one word changes the cloth.
Pull the gold thread to verify each band. Instruction-like mail is held back
with snapped threads, single sentences can be forgotten on request, promises
can be marked kept or snoozed, and replies are drafted for the owner to send.
English and Indonesian promises both parse. Nothing is summarised away.

The GitHub credential never enters the Sprite. Lusi calls GitHub through
a Sprites connector gateway and sends no `Authorization` header; the gateway
identifies the Sprite and attaches the stored credential outside the machine.

## What a judge can do in one minute

1. Open the demo. The loom opens on the most urgent promise: two late, two due
   within seven days, two questions waiting, one held back. Pull the gold
   thread and each band knots shut as its words verify.
2. Open Maya's row, press **Draft reply**, the draft quotes her exact
   words and the due date. **Mark kept** takes a promise off the open board.
3. Type in the sample letter (Indonesian works), watch the live preview, then **Add to Lusi**.
   Press **Run the proof** for 14 checks on a fresh copy, or download the
   calendar file and the hash-checked proof pack.
4. Forget `Lantern Street`, only that sentence goes; Sam's roof-repair
   promise stays word for word. **Undo** brings it back.
5. Type a GitHub `owner/name`, press **Fetch open issues**, open issues
   arrive as letters through the connector. **Check connector** makes a real
   gateway call and reports how many open issues it saw. Locally, with no
   connector granted, both honestly say not-connected.

Seed letters are labelled examples with dates relative to today, so the board
reads the same during judging as on submission day.

## Run it

Python 3 standard library only. No dependencies, no model calls, no cost.

```bash
cd app && PORT=8080 python3 server.py
# open http://localhost:8080
python3 -m unittest discover -s tests -v   # from this folder
```

Optional environment:

| Variable | Meaning |
|---|---|
| `PORT` | Listen port (default 8080, the Sprite `http` service port) |
| `POSTMARK_STATE` | JSON state file on the Sprite disk; letters and log survive restarts |
| `SPRITES_GATEWAY_BASE` | Full connector gateway base, e.g. `http://sprite.internal/v1/gateway/github/conn_xxx` |
| `POSTMARK_GITHUB_REPO` | Default `owner/name` for connector proof |
| `POSTMARK_OWNER_TOKEN` | If set, posting/forgetting/answering/undo/import require this owner key; leave unset for an open judging demo |

## Deploy on a Sprite

See [docs/DEPLOY.md](docs/DEPLOY.md) for the exact commands: create the
Sprite with an `http:8080` service, grant the GitHub connector to it in the
Fly dashboard, copy this folder in, run `scripts/setup-sprite.sh` inside the
Sprite, make the URL public, then prove the connector from the page itself.

## How it works

- `app/engine.py`, deterministic commitment engine: promise extraction (ISO dates,
  `tomorrow`, `in N days`, `next week`, `by Jan 5`), exact-word keeping,
  secret redaction, injection quarantine, one-sentence forget, undo
  checkpoints, hash-chained log, optional JSON persistence.
- `app/connector.py`, Sprites gateway client. Validates `owner/name`,
  quotes paths, never sends `Authorization`, and only claims *connected*
  after a real gateway call answers.
- `app/server.py`, departure-board page (next promise full-bleed, agent log console,
  ranked board rows with proof drawer, filter/search/keyboard, add / forget /
  held-back / GitHub connector) plus a
  small JSON API. Security headers, cross-origin posts refused, optional
  owner key for mutations on a public URL.
- `tests/test_postmark.py`, unit tests including negative controls:
  negation is not a promise, invalid dates ignored, secrets redacted,
  duplicates deduped, simulate saves nothing, tampered log detected,
  connector proof requires a real call.

## Honest limits

- Promise detection is deterministic pattern matching, not a language model;
  unusual phrasing can be missed, and the live preview shows what would be filed
  before anything is saved.
- Quarantine is a phrase list, a seatbelt rather than a proof.
- One owner, one board; state is one JSON file on the Sprite disk.
- Drafts are for the owner to send; Lusi never sends mail itself.

Design system: [docs/DESIGN.md](docs/DESIGN.md). Research mapping: [docs/REFERENCES.md](docs/REFERENCES.md).
Motion frames (deterministic, stdlib): `python3 scripts/render_frames.py frames/`.
Submission drafts: [docs/SUBMISSION.md](docs/SUBMISSION.md).
