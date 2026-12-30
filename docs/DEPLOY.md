# Deploy Duepost on a Sprite — exact steps

Prereqs: Fly.io account on the Free plan ($1 welcome credit, no card — do not
add a card), flyctl v0.5.34 or later (`fly version`), `fly auth login` done.
Deadline: before midnight PST 1 Jan 2027 = 2 Jan 2027 14.59 WIB. Winners are
emailed 4–7 Jan, so keep the Sprite and its public URL alive until then; the
$1 credit expires 6 Jan 2027, check usage before judging ends and never add
a card without the owner's decision.

## 1. Create the Sprite (owner's machine)

```bash
fly sprites create postmark --skip-console --service http:8080
fly sprites url postmark        # prints the Sprite URL (private for now)
```

## 2. Grant the GitHub connector (Fly dashboard, owner only)

Organization → **Connectors** → **Add connection** → **GitHub** → approve the
GitHub OAuth consent. Open the new connector and grant access to the
`postmark` Sprite (deny-by-default policy: allow only this Sprite, and only
the GitHub paths Duepost needs — reading issues and posting comments).
This consent is the owner's step; nobody else can click it.

## 3. Copy the code in and register the service

```bash
# from the folder containing postmark-sprite/
fly sprites console -s postmark   # or scp/rsync the folder in first
```

Inside the Sprite, in the copied `postmark-sprite/` folder:

```bash
bash scripts/setup-sprite.sh
```

The script runs the unit tests, prints the connector gateway base from
`sprite-env connectors find github`, and registers Duepost as the `http`
service on port 8080 with state on the Sprite disk
(`POSTMARK_STATE=$HOME/postmark-state.json`). If it cannot find a granted
GitHub connector it stops and says so — fix step 2 first.

Set the gateway base it printed, plus the repo to prove against, as service
environment if the script asks you to. The value looks like
`http://sprite.internal/v1/gateway/github/conn_xxx` on Sprites 2
(`https://api.sprites.dev/v1/gateway/github/conn_xxx` on Sprites 1).
It is not a secret; the credential stays in the Fly organization.

Optional owner key (recommended after judging, or during if the demo should
be read-only for strangers): set `POSTMARK_OWNER_TOKEN` in the service env.
Mutations then require the key typed into the page's owner-key field.

## 4. Make the demo public and prove it

```bash
fly sprites config update postmark --url-auth public
curl -s https://<sprite-url>/health
```

Open the URL, type the GitHub `owner/name`, press **Prove connector**. It
must say *Connector proven live* with an open-issue count — that is a real
gateway call from inside the Sprite, with no Authorization header and no key
on the machine. Then **Fetch open issues** and watch them land on the desk.
Screenshot that state for the submission post.

## 5. Submit (owner approves exact text first)

- Public code link: the GitHub repo (see docs/SUBMISSION.md).
- Demo link: the public Sprite URL.
- Post on X / Bluesky / LinkedIn / Reddit tagging @flydotio, link in form.
- Form: name, email, agent name, 1–2 sentence description, code link, demo
  link, post link, connector used (GitHub).
