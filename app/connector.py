import json, os, re, subprocess, urllib.error, urllib.parse, urllib.request

REPO = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})/[A-Za-z0-9_][A-Za-z0-9_.-]{0,99}$")
GATEWAY_URL = re.compile(r"https?://[^\s\"']+/gateway/github/[^\s\"'/]+")

def _discover_gateway():
    """Inside a Sprite, ask sprite-env for the granted GitHub gateway base.

    Returns "" anywhere else. The gateway base is not a secret; the
    credential stays in the Fly organization, outside the Sprite.
    """
    try:
        out = subprocess.run(["sprite-env", "connectors", "find", "github"],
                             capture_output=True, text=True, timeout=10)
    except Exception:
        return ""
    m = GATEWAY_URL.search((out.stdout or "") + "\n" + (out.stderr or ""))
    return m.group(0).rstrip("/") if m else ""

class Gateway:
    """Sprites connector: key stays outside Sprite, never send Authorization.

    SPRITES_GATEWAY_BASE is the full gateway base for one connection, e.g.
    http://sprite.internal/v1/gateway/github/conn_xxx  (Sprites 2)
    https://api.sprites.dev/v1/gateway/github/conn_xxx (Sprites 1)
    Inside the Sprite, `sprite-env connectors find github` prints it.
    """
    def __init__(self, base=None, opener=None):
        self.base = (base or os.environ.get("SPRITES_GATEWAY_BASE", "")).rstrip("/")
        # A base without the connector id segment answers HTTP 404 from the
        # gateway; rediscover the full base inside the Sprite instead.
        if base is None and not GATEWAY_URL.fullmatch(self.base or ""):
            self.base = _discover_gateway() or self.base
        self.opener = opener or urllib.request.urlopen

    def _repo(self, repo):
        repo = (repo or os.environ.get("POSTMARK_GITHUB_REPO", "")).strip()
        if not REPO.match(repo):
            raise ValueError("repo must look like owner/name")
        return repo

    def _call(self, method, path, payload=None):
        if not self.base:
            return {"connected": False, "configured": False,
                    "reason": "no gateway configured locally; grant connector in Sprite"}
        req = urllib.request.Request(
            self.base + path, method=method,
            data=json.dumps(payload).encode() if payload is not None else None,
            headers={"Content-Type": "application/json", "Accept": "application/json"})
        # Deliberately no Authorization header: gateway identifies the Sprite
        # and attaches the stored credential outside the machine.
        try:
            with self.opener(req, timeout=10) as r:
                raw = r.read().decode() or "{}"
                return {"connected": True, "configured": True, "status": r.status,
                        "body": json.loads(raw)}
        except urllib.error.HTTPError as e:
            return {"connected": False, "configured": True, "status": e.code,
                    "reason": "gateway answered HTTP %s; check connector grant and policy" % e.code}
        except Exception as e:
            return {"connected": False, "configured": True,
                    "reason": "gateway unreachable from here (%s); this call only works inside the Sprite" % type(e).__name__}

    def list_issues(self, repo=None):
        repo = self._repo(repo)
        owner, name = repo.split("/", 1)
        path = "/repos/%s/%s/issues?state=open&per_page=20" % (
            urllib.parse.quote(owner, safe=""), urllib.parse.quote(name, safe=""))
        return self._call("GET", path)

    def post_reply(self, repo, number, body):
        repo = self._repo(repo)
        if not str(number).isdigit():
            raise ValueError("issue number must be digits")
        owner, name = repo.split("/", 1)
        path = "/repos/%s/%s/issues/%s/comments" % (
            urllib.parse.quote(owner, safe=""), urllib.parse.quote(name, safe=""), number)
        return self._call("POST", path, {"body": str(body)[:10000]})

    def proof(self, repo=None):
        """Real proof = a real gateway call. Configured alone is not connected."""
        if not self.base:
            return {"connected": False, "configured": False,
                    "authorization_header_sent": False, "key_on_sprite": False,
                    "note": "local honest not-connected"}
        try:
            repo = self._repo(repo)
        except ValueError:
            return {"connected": False, "configured": True,
                    "authorization_header_sent": False, "key_on_sprite": False,
                    "note": "gateway configured but no repo named; set POSTMARK_GITHUB_REPO or pass repo to prove it"}
        out = self.list_issues(repo)
        issues = out.get("body") if isinstance(out.get("body"), list) else []
        return {"connected": bool(out.get("connected")), "configured": True,
                "status": out.get("status"), "repo": repo,
                "open_issues_seen": len(issues),
                "authorization_header_sent": False, "key_on_sprite": False,
                "note": out.get("reason") or "gateway holds credential; Sprite sent no Authorization header and holds no key"}
