#!/usr/bin/env python3
"""Opal Palace: the program. The memory is a GitHub repository of its own, cloned in this session. Every save is a new file
and goes straight to its main branch. Runs from any folder; with more than one memory cloned here, add --palace <folder>.

Read
  start [project] [--package WPn]     what a chat or a thread reads first
  board                               every work package and its state
  read <id>                           one entry or one package, whole
  find <words>                        every line that has all the words
Save (the text comes on standard input; add --by "<who>" in a thread)
  save fact|preference|note|decision|change "<title>" [--in <project>] [--replaces <id>]
  file <project> <path of a file here>           puts a small result into the project's files
  project new "<Name>" "<what it is, in one line>"
Work packages
  package new <project> "<title>" [--big]        the brief on standard input; prints its number
  package approve WPn --by "<who>" [--only "<what the yes covers>"]
                                                 the person said yes to a big one; also the next yes, when it stands at "blocked"
  package take WPn --by "<thread>"               one thread only: the second one is refused
  package report WPn done|blocked --by "<thread>"   the report on standard input; the same thread may renew it
  package release WPn                            a thread gave up: it is free again, and a big one waits for a new yes
Private lines (locked with the passphrase; saving needs no passphrase, reading does)
  private save [--in <project>]                  the line on standard input
  private read                                   needs an open lock
  pass lock | pass open                          the line that the person's window sent, on standard input; PASS keeps the lock open 5 hours in this chat
  pass set | pass check                          the same, with the phrase itself, where no window can be drawn
The keeper
  tidy begin --by "<who>" | tidy finish <id> <id> ... | tidy stop
A new palace
  init "<name of the person>"                    in the clone of an empty repository: puts the first pages into it
  setup done                                     the first chat has gone through everything
"""
import base64, contextlib, datetime, fcntl, hashlib, json, os, pathlib, re, secrets, shutil, signal, subprocess, sys, tempfile, time, unicodedata

HERE = None  # the clone of the memory: main() finds it
MARK, FORMAT = "opal.json", 1  # the file that says "this repository is a memory", and the newest layout this program knows
OPEN_HOURS, KEEPER_HOURS, STUCK_HOURS = 5, 2, 24
BUSY = re.compile(r"\b429\b|\b50[0234]\b|too many concurrent|timed out|early EOF|Could not resolve|Connection reset|unexpected disconnect", re.I)
KINDS = {"fact": "core/inbox", "preference": "core/inbox", "note": "core/inbox", "decision": "core/decisions", "change": "core/changelog"}

def git(*a, cwd=None, check=True, stdin=None):
    for n in range(6):
        r = subprocess.run(["git", "-c", "user.name=Opal Palace", "-c", "user.email=palace@opal.invalid", *a],
                           cwd=cwd or HERE, capture_output=True, text=True, input=stdin)
        if r.returncode == 0 or a[0] not in ("fetch", "push", "ls-remote") or not BUSY.search(r.stderr): break
        time.sleep(2 ** n * 0.5 + secrets.randbelow(100) / 100)
    if check and r.returncode:
        stop("git " + a[0] + " failed: " + (r.stderr or r.stdout).strip()[-400:])
    return r
def stop(text):
    print("NOT DONE: " + text); sys.exit(1)
class Refused(Exception):
    pass

def top(d):
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=d, capture_output=True, text=True)
    return pathlib.Path(r.stdout.strip()) if r.returncode == 0 else None
def locate(given, empty=False):
    """The memory's clone: the folder that was named, the one this runs in, or the only one nearby."""
    if given or empty:
        d = pathlib.Path(given or ".").expanduser(); t = top(d) if d.is_dir() else None
        if not t or not (empty or (t / MARK).exists()): stop(f"{d} is not the clone of a memory.")
        return t
    t = top(pathlib.Path.cwd())
    if t and (t / MARK).exists(): return t
    roots = {pathlib.Path.cwd(), pathlib.Path.cwd().parent, pathlib.Path.home(), *pathlib.Path("/home").glob("*")}
    near = {f.parent.resolve() for d in roots for g in (MARK, "*/" + MARK, "*/*/" + MARK) for f in d.glob(g) if (f.parent / ".git").exists() and ".git" not in f.parent.parts}
    if len(near) == 1: return near.pop()
    if near: stop("more than one memory is cloned here. Add --palace <folder>: " + ", ".join(map(str, sorted(near))))
    stop("the memory is not cloned in this session. Connect and clone its repository first; the project instructions name it.")

# ---- the palace is read and written in a tree of its own, so a thread's branch and its unfinished work are never touched
def common():
    d = pathlib.Path(git("rev-parse", "--git-common-dir").stdout.strip())
    return d if d.is_absolute() else (HERE / d).resolve()
@contextlib.contextmanager
def tree():
    base = common(); wt = base / "palace-tree"
    with open(base / "palace.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        fresh(wt)
        f = wt / MARK
        if not f.exists(): stop("the main branch of this repository is not a memory: opal.json is missing.")
        if json.loads(f.read_text())["format"] > FORMAT: stop("this memory was written by a newer Opal Palace. Update the plugin; nothing was read or saved.")
        yield wt
def fresh(wt):
    git("fetch", "-q", "origin", "+refs/heads/main:refs/remotes/origin/main")
    if not (wt / ".git").exists():
        git("worktree", "prune"); git("worktree", "add", "-q", "--detach", str(wt), "origin/main")
    git("reset", "-q", "--hard", "origin/main", cwd=wt); git("clean", "-qfd", cwd=wt)

def publish(write, message):
    """write(tree) makes the files. It runs again on the newest state each time another chat was faster."""
    with tree() as wt:
        for n in range(40):
            made = write(wt)
            git("add", "-A", cwd=wt)
            if git("diff", "--cached", "--quiet", cwd=wt, check=False).returncode == 0:
                return made
            git("commit", "-qm", "palace: " + message, cwd=wt)
            r = git("push", "-q", "origin", "HEAD:refs/heads/main", cwd=wt, check=False)
            if r.returncode == 0:
                return made
            if not re.search(r"non-fast-forward|fetch first|stale info|cannot lock ref|failed to update ref|incorrect old value", r.stderr):
                b = "palace/" + stamp()
                r2 = git("push", "-q", "origin", "HEAD:refs/heads/" + b, cwd=wt, check=False)
                if r2.returncode:
                    stop("GitHub refused the main branch and a branch of its own. Keep the text in your report.\n" + (r.stderr + r2.stderr)[-600:])
                print(f"MAIN IS CLOSED to this thread: saved on the branch {b}. The next chat that may write to main takes it in.\n  " + r.stderr.strip()[-200:])
                return made
            time.sleep(min(3, 0.05 * 2 ** min(n, 5)) * (0.5 + secrets.randbelow(100) / 100))
            fresh(wt)
        stop("other chats kept saving at the same moment. Try again.")

def collect():
    """Takes in, once, what threads had to leave on palace/ branches. A cloud session cannot delete a branch, so each one is remembered."""
    refs = [l.split("\t")[1][11:] for l in git("ls-remote", "--heads", "origin", "palace/*", check=False).stdout.splitlines()]
    if not refs: return
    with tree() as wt: seen = {f.name for f in (wt / "core/taken-in").glob("*")}
    for b in refs:
        mark = b.replace("/", "_")
        if mark in seen: continue
        git("fetch", "-q", "origin", f"+refs/heads/{b}:refs/remotes/origin/{b}")
        def write(wt, b=b, mark=mark):
            if (wt / "core/taken-in" / mark).exists(): return
            have = set(git("ls-tree", "-r", "--name-only", "HEAD", cwd=wt).stdout.splitlines())
            for f in git("diff-tree", "-r", "--root", "--no-commit-id", "--name-only", "--diff-filter=A", "origin/" + b).stdout.splitlines():
                if f not in have and re.match(r"(core|projects|packages)/", f):
                    put(wt / f, git("show", f"origin/{b}:{f}").stdout)
            put(wt / "core/taken-in" / mark, "")
        publish(write, "taken in from " + b)

# ---- entries
def now(): return datetime.datetime.now(datetime.timezone.utc)
def stamp(): return now().strftime("%Y%m%d-%H%M%S-") + secrets.token_hex(2)
def slug(t): return re.sub(r"[^a-z0-9]+", "-", plain(t)).strip("-")[:48] or "entry"
def plain(t): return "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c)).lower()
def put(p, s): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s, encoding="utf-8")
def text_in():
    t = "" if sys.stdin.isatty() else sys.stdin.read().strip()
    if not t: stop("the text comes on standard input, and there was none.")
    return t
def entry(head, body): return "".join(f"{k}: {v}\n" for k, v in head.items() if v) + "---\n" + body.rstrip() + "\n"
def parse(p):
    s = p.read_text(encoding="utf-8"); h, _, b = s.partition("\n---\n")
    head = dict(l.split(": ", 1) for l in h.splitlines() if ": " in l)
    return head, b.strip()
def entries(wt, *folders):
    return [(p, *parse(p)) for f in folders for p in sorted((wt / f).glob("*.md"))]
def project_dir(wt, name):
    s = slug(name)
    if (wt / "projects" / s / "now.md").exists(): return "projects/" + s
    have = ", ".join(sorted(p.parent.name for p in wt.glob("projects/*/now.md"))) or "none"
    raise Refused(f"no project '{name}'. There is: {have}.")
def by(): return opt("--by") or "chat"
ARGS = []
def opt(name, flag=False):
    if name not in ARGS: return None
    i = ARGS.index(name)
    if flag: ARGS.pop(i); return True
    if i + 1 >= len(ARGS): stop(name + " needs a value.")
    v = ARGS[i + 1]; del ARGS[i:i + 2]; return v

def save(kind, title, body, proj, who, replaces):
    if kind not in KINDS: stop("the kinds are " + ", ".join(KINDS))
    if kind == "decision" and not re.search(r"(?m)^Why: \S", body): stop("a decision needs a line that starts with 'Why: '.")
    i = f"{stamp()}-{slug(title)}"
    def write(wt):
        d = KINDS[kind]
        if proj: d = project_dir(wt, proj) + ("/decisions" if kind == "decision" else "/notes")
        if replaces and not list(wt.glob(f"**/{replaces}.md")): raise Refused("no entry " + replaces)
        put(wt / d / f"{i}.md", entry(dict(kind=kind, title=title, date=now().isoformat(timespec="minutes"), by=who, replaces=replaces), body))
    publish(write, f"{kind}: {title}" + (f" ({slug(proj)})" if proj else ""))
    print(f"Saved: {i}")

# ---- work packages
def packages(wt):
    out = []
    for p in sorted(wt.glob("packages/WP*/brief.md"), key=lambda q: int(q.parent.name[2:])):
        h, b = parse(p); d = p.parent; get = lambda f: parse(d / f)[0] if (d / f).exists() else None
        rep, take, yes = get("report.md"), get("taken.md"), get("approved.md")
        if rep: st = rep["result"]
        elif take:
            age = (now() - datetime.datetime.fromisoformat(take["date"])).total_seconds() / 3600
            st = "active" if age < STUCK_HOURS else "stuck?"
        else: st = "waits for a yes" if h.get("size") == "big" and not yes else "ready"
        out.append(dict(id=d.name, title=h["title"], project=h["project"], size=h.get("size", "small"), state=st, by=(take or {}).get("by", ""), only=(yes or {}).get("only", ""), body=b))
    return out
def board(ps):
    if not ps: return "Work packages: none."
    order = ["ready", "waits for a yes", "active", "stuck?", "blocked", "done"]
    rows = [f"  {p['id']} [{p['state']}] {p['title']} · {p['project']} · {p['size']}" + (f" · {p['by']}" if p["by"] else "") + (f" · the yes covers only: {p['only']}" if p["only"] else "") for p in sorted(ps, key=lambda p: (order.index(p["state"]), int(p["id"][2:])))]
    return "Work packages:\n" + "\n".join(rows)
def shelve(d, *gone):
    """A package goes on or starts again: its report stays readable as an earlier one."""
    if (d / "report.md").exists(): (d / "report.md").rename(d / f"earlier-{stamp()}.md")
    for f in gone: (d / f).unlink(missing_ok=True)
def package(cmd):
    who, big, limit = by(), opt("--big", True), opt("--only"); rest = list(ARGS); t = now().isoformat(timespec="minutes")
    if cmd == "new":
        proj, title = rest[:2]; body = text_in(); got = {}
        def write(wt):
            d = project_dir(wt, proj); n = max([int(p.name[2:]) for p in wt.glob("packages/WP*")] or [0]) + 1; got["id"] = f"WP{n}"
            put(wt / f"packages/WP{n}/brief.md", entry(dict(title=title, project=d[9:], size="big" if big else "small", date=t, by=who), body))
        publish(write, "package: " + title); print(f"Saved: {got['id']}" + (", big: it waits for a yes" if big else ", ready")); return
    w = rest[0].upper(); got = {}
    def change(what, act):
        """act(folder, package) changes the package's files, or refuses. It sees the newest state each time."""
        def write(wt):
            p = next((x for x in packages(wt) if x["id"] == w), None)
            if not p: raise Refused(f"there is no {w}.")
            got.update(p); act(wt / "packages" / w, p)
        publish(write, f"{w} {what}")
    def need(p, ok):
        if not ok: raise Refused(f"{w} is '{p['state']}'" + (f", taken by {p['by']}" if p["by"] else "") + ".")
    if cmd == "approve":
        def act(d, p):
            need(p, p["state"] == "waits for a yes" or p["size"] == "big" and p["state"] == "blocked")
            shelve(d, "taken.md"); put(d / "approved.md", entry(dict(date=t, by=who, only=limit and " ".join(limit.split())), ""))
        change("approved", act); print(f"{w} may start." + (f" The yes covers only: {limit}" if limit else ""))
    elif cmd == "take":
        def act(d, p): need(p, p["state"] == "ready"); put(d / "taken.md", entry(dict(date=t, by=who), ""))
        change("taken", act); print(f"{w} is yours. Its brief:\n"); start(None, w)
    elif cmd == "report":
        if len(rest) < 2 or rest[1] not in ("done", "blocked"): stop("say done or blocked.")
        text = text_in()
        def act(d, p):
            need(p, p["state"] in ("active", "stuck?", "ready") or p["by"] == who)
            if rest[1] == "done" and p["only"]: raise Refused(f"the yes for {w} covers only: {p['only']}. Report it as blocked, and say what the next yes would be for.")
            put(d / "report.md", entry(dict(result=rest[1], date=t, by=who), text))
        change("report", act); print(f"{w} is {rest[1]}.")
    elif cmd == "release":
        change("released", lambda d, p: shelve(d, "taken.md", "approved.md")); print(w + (" waits for a new yes." if got["size"] == "big" else " is free again."))
    else: stop("package new, approve, take, report or release.")

# ---- the lock
def crypto():
    try: import cryptography  # noqa: F401
    except ImportError: subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "cryptography"], check=True)
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
    return dict(hashes=hashes, ser=serialization, Priv=X25519PrivateKey, Pub=X25519PublicKey, AES=AESGCM, HKDF=HKDF, Scrypt=Scrypt)
b64 = lambda b: base64.b64encode(b).decode(); un = base64.b64decode
def phrase():
    p = "".join(c for c in plain(sys.stdin.read()) if c.isalnum())
    return p
def kek(C, p, salt): return C["Scrypt"](salt=salt, length=32, n=2 ** 16, r=8, p=1).derive(p.encode())
def line_key(C, shared): return C["HKDF"](algorithm=C["hashes"].SHA256(), length=32, salt=None, info=b"opal-line").derive(shared)
def held(): return pathlib.Path(tempfile.gettempdir()) / f"opal-open-{os.getuid()}.json"
def raw(C, k): return k.private_bytes(C["ser"].Encoding.Raw, C["ser"].PrivateFormat.Raw, C["ser"].NoEncryption())
# The window in which a passphrase is typed (art/lock.src.js) makes and reads the same lines: parts in base64url, joined by dots,
# and six signs at the end that show a slip in copying. The words themselves never reach this program that way.
def u64(b): return base64.urlsafe_b64encode(b).decode().rstrip("=")
def total(t): return u64(hashlib.sha256(t.encode()).digest())[:6]
def line(*parts): t = ".".join(u64(b) for b in parts); return t + "." + total(t)
def parts(t, sizes):
    found = re.findall(r"[\w-]+(?:\.[\w-]+)+", t); t = max(found, key=len, default="")
    body, _, end = t.rpartition(".")
    if not body or total(body) != end: stop("the line was copied with a mistake. Read the person's message again and copy it exactly.")
    out = [base64.urlsafe_b64decode(x + "=" * (-len(x) % 4)) for x in body.split(".")]
    if [len(b) for b in out] != sizes: stop("that is not the line this needs.")
    return out
def asked(): return pathlib.Path(tempfile.gettempdir()) / f"opal-ask-{os.getuid()}.json"
def keep(f, d): f.unlink(missing_ok=True); f.touch(mode=0o600); f.write_text(json.dumps(d))
def half(C, k): return k.public_key().public_bytes(C["ser"].Encoding.Raw, C["ser"].PublicFormat.Raw)
def new_lock(lock):
    def write(wt):
        if (wt / "core/lock.json").exists(): raise Refused("a passphrase is set already.")
        put(wt / "core/lock.json", json.dumps(lock, indent=1) + "\n")
    publish(write, "the lock is set"); print("The passphrase is set.")
def passed(k, lock):
    keep(held(), dict(until=time.time() + OPEN_HOURS * 3600, key=b64(k), of=lock["public"]))
    print("PASS, until " + (now() + datetime.timedelta(hours=OPEN_HOURS)).strftime("%H:%M UTC") + " in this chat")
def lock_cmd(cmd):
    if cmd not in ("set", "check", "lock", "ask", "open"): stop("pass lock, pass open, pass set or pass check.")
    C = crypto()
    if cmd == "lock":
        salt, nonce, key, pub = parts(sys.stdin.read(), [16, 12, 48, 32])
        new_lock(dict(v=1, salt=b64(salt), nonce=b64(nonce), key=b64(key), public=b64(pub))); return
    if cmd == "set":
        p = phrase()
        if not 20 <= len(p) <= 120: stop("a passphrase has 20 to 120 letters and digits. Spaces and punctuation are not counted.")
        k = C["Priv"].generate(); salt, nonce = os.urandom(16), os.urandom(12)
        new_lock(dict(v=1, salt=b64(salt), nonce=b64(nonce), key=b64(C["AES"](kek(C, p, salt)).encrypt(nonce, raw(C, k), b"opal-lock")), public=b64(half(C, k)))); return
    with tree() as wt:
        f = wt / "core/lock.json"
        if not f.exists(): stop("no passphrase is set yet.")
        lock = json.loads(f.read_text())
    if cmd == "ask":
        # one key for one answer, kept here for half an hour: a line from another chat, or an old one, opens nothing
        me = C["Priv"].generate(); keep(asked(), dict(until=time.time() + 1800, key=b64(raw(C, me))))
        print(line(un(lock["salt"]), un(lock["nonce"]), un(lock["key"]), half(C, me))); return
    if cmd == "open":
        e, nonce, sealed = parts(sys.stdin.read(), [32, 12, 48])
        a = asked(); d = json.loads(a.read_text()) if a.exists() else {}
        if d.get("until", 0) < time.time(): a.unlink(missing_ok=True); stop("this chat is not waiting for an answer, or it waited too long. Show the window again.")
        try:
            shared = C["Priv"].from_private_bytes(un(d["key"])).exchange(C["Pub"].from_public_bytes(e))
            k = C["AES"](C["HKDF"](algorithm=C["hashes"].SHA256(), length=32, salt=None, info=b"opal-envelope").derive(shared)).decrypt(nonce, sealed, None)
            if b64(half(C, C["Priv"].from_private_bytes(k))) != lock["public"]: raise ValueError
        except Exception: print("FAIL"); sys.exit(1)
        a.unlink(missing_ok=True); passed(k, lock); return
    p = phrase()
    try: k = C["AES"](kek(C, p, un(lock["salt"]))).decrypt(un(lock["nonce"]), un(lock["key"]), b"opal-lock")
    except Exception: print("FAIL"); sys.exit(1)
    passed(k, lock)
def private(cmd):
    C = crypto()
    if cmd == "save":
        proj, body = opt("--in"), text_in(); i = stamp()
        def write(wt):
            f = wt / "core/lock.json"
            if not f.exists(): raise Refused("no passphrase is set yet, so nothing can be locked.")
            e = C["Priv"].generate(); nonce = os.urandom(12)
            key = line_key(C, e.exchange(C["Pub"].from_public_bytes(un(json.loads(f.read_text())["public"]))))
            data = json.dumps(dict(date=now().date().isoformat(), project=proj, text=body), ensure_ascii=False).encode()
            pub = e.public_key().public_bytes(C["ser"].Encoding.Raw, C["ser"].PublicFormat.Raw)
            put(wt / f"core/private/{i}.json", json.dumps(dict(from_=b64(pub), nonce=b64(nonce), text=b64(C["AES"](key).encrypt(nonce, data, None)))) + "\n")
        publish(write, "a private line"); print("Saved and locked: " + i); return
    h = held(); d = json.loads(h.read_text()) if h.exists() else {}
    if d.get("until", 0) < time.time():
        h.unlink(missing_ok=True); stop("the lock is closed. Ask for the passphrase first.")
    k = C["Priv"].from_private_bytes(un(d["key"]))
    with tree() as wt:
        if json.loads((wt / "core/lock.json").read_text())["public"] != d.get("of"): stop("the lock is closed. Ask for the passphrase first.")
        fs = sorted((wt / "core/private").glob("*.json"))
        for f in fs:
            x = json.loads(f.read_text()); t = json.loads(C["AES"](line_key(C, k.exchange(C["Pub"].from_public_bytes(un(x["from_"]))))).decrypt(un(x["nonce"]), un(x["text"]), None))
            print(f"[{t['date']}{' · ' + t['project'] if t['project'] else ''}] {t['text']}   ({f.stem})")
        if not fs: print("No private lines.")

# ---- reading
def start(proj, wp=None):
    with tree() as wt:
        ps = packages(wt)
        pk = next((p for p in ps if p["id"] == (wp or "").upper()), None)
        if wp and not pk: raise Refused(f"there is no {wp}.")
        if pk: proj = pk["project"]
        d = project_dir(wt, proj) if proj else None
        show = lambda f: re.sub(r"(?s)<!--.*?-->\n?", "", (wt / f).read_text(encoding="utf-8")).strip()
        if pk: print(f"# {pk['id']}: {pk['title']} ({pk['project']}, {pk['size']}, {pk['state']})\n{pk['body']}\n")
        if pk and pk["only"]: print(f"**THE YES COVERS ONLY: {pk['only']}.** Do nothing of this package beyond that. When it is finished, report `blocked` and say what the next yes would be for.\n")
        if pk:
            for f in sorted((wt / "packages" / pk["id"]).glob("earlier-*.md")): h, b = parse(f); print(f"## An earlier report, by {h['by']}, {h['date'][:16]}: {h['result']}\n{b}\n")
        print(show("core/preferences.md") + "\n")
        if not pk: print(show("core/identity.md") + "\n")
        dead = {h.get("replaces") for _, h, _ in entries(wt, "core/decisions", *(x.relative_to(wt).as_posix() for x in wt.glob("projects/*/decisions")))}
        def new(folder, what):
            es = entries(wt, folder)
            if es: print(f"{what}, newest last. They are newer than the pages and win where the two disagree:\n" + "\n".join(f"- [{h['date'][:16]} · {h['kind']} · {h['by']}] {h['title']}: {b}" for _, h, b in es) + "\n")
        def decided(folder, what):
            es = [(p, h) for p, h, _ in entries(wt, folder) if p.stem not in dead]
            if es: print(f"{what} (read <id> gives the reason):\n" + "\n".join(f"- {h['date'][:10]} {h['title']}   {p.stem}" for p, h in es[-40:]) + "\n")
        new("core/inbox", "New and not tidied yet")
        if not pk: decided("core/decisions", "Decisions that belong to no project")
        if d:
            print(show(d + "/now.md") + "\n"); new(d + "/notes", "New notes in this project"); decided(d + "/decisions", "Decisions in this project")
            fs = [f.relative_to(wt).as_posix() for f in (wt / d / "files").rglob("*") if f.is_file()]
            if fs: print("Files: " + ", ".join(fs) + "\n")
        print("Projects:\n" + ("\n".join(f"- {f.parent.name}: " + (re.search(r"(?m)^What: (.*)$", f.read_text(encoding='utf-8')) or [0, ""])[1] for f in sorted(wt.glob("projects/*/now.md"))) or "- none") + "\n")
        if not pk: print(board(ps))
        n = len(entries(wt, "core/inbox", *(x.relative_to(wt).as_posix() for x in wt.glob("projects/*/notes"))))
        if n >= 15 and not pk: print(f"\n{n} notes wait for the keeper.")
        if not (wt / "core/lock.json").exists() and not pk: print("\nNo passphrase is set: gated requests are refused, and private lines cannot be saved.")
def read(i):
    with tree() as wt:
        if re.fullmatch(r"(?i)wp\d+", i):
            d = wt / "packages" / i.upper()
            if not d.exists(): raise Refused(f"there is no {i.upper()}.")
            for p in [d / "brief.md", *sorted(d.glob("earlier-*.md")), d / "approved.md", d / "taken.md", d / "report.md"]:
                if p.exists(): print(f"--- {p.stem}\n" + p.read_text(encoding="utf-8"))
            return
        for p in wt.glob("**/*.md"):
            if p.stem == i: print(p.read_text(encoding="utf-8")); return
    raise Refused("nothing is called " + i)
def find(words):
    ws, n = [plain(w) for w in words], 0
    with tree() as wt:
        for p in sorted(wt.glob("**/*.md")):
            if p.name == "CLAUDE.md": continue
            for l in p.read_text(encoding="utf-8").splitlines():
                if all(w in plain(l) for w in ws) and n < 40: print(f"{p.relative_to(wt)}: {l.strip()[:220]}"); n += 1
    if not n: print("Nothing found.")

# ---- the keeper: one at a time, for the whole palace
def desk(): return pathlib.Path(tempfile.gettempdir()) / f"opal-tidy-{os.getuid()}"
def tidy(cmd):
    f = "core/keeper.json"
    if cmd == "begin":
        who, mark = by(), stamp()
        def write(wt):
            if (wt / f).exists():
                k = json.loads((wt / f).read_text())
                if time.time() - k["since"] < KEEPER_HOURS * 3600: raise Refused(f"{k['by']} is tidying already.")
            put(wt / f, json.dumps(dict(by=who, since=time.time(), mark=mark)) + "\n")
        publish(write, "tidying begins")
        with tree() as wt:
            es = entries(wt, "core/inbox", *sorted(x.relative_to(wt).as_posix() for x in wt.glob("projects/*/notes")))
            work = desk(); shutil.rmtree(work, ignore_errors=True)
            for p in [wt / "core/identity.md", wt / "core/preferences.md", *wt.glob("projects/*/now.md")]: put(work / p.relative_to(wt), p.read_text(encoding="utf-8"))
            print(f"The palace is yours for {KEEPER_HOURS} hours. Edit the pages in {work}, then: tidy finish <the ids you folded in>\n")
            for p, h, b in es: print(f"{p.stem}  ({p.parent.relative_to(wt)})\n  [{h['date'][:16]} · {h['kind']} · {h['by']}] {h['title']}: {b}\n")
            if not es: print("There is nothing to tidy.")
        return
    def write(wt):
        if not (wt / f).exists(): raise Refused("nobody began to tidy.")
        (wt / f).unlink()
        if cmd == "stop": return
        for p in desk().rglob("*.md"): put(wt / p.relative_to(desk()), p.read_text(encoding="utf-8"))
        for i in ARGS:
            hit = [p for p in wt.glob(f"**/{i}.md") if p.parent.name in ("inbox", "notes")]
            if not hit: raise Refused(f"no new note is called {i}.")
            hit[0].unlink()
    publish(write, "tidied" if cmd == "finish" else "tidying stopped"); shutil.rmtree(desk(), ignore_errors=True); print("Done." if cmd == "finish" else "Stopped, nothing changed.")

def new_project(name, what):
    s = slug(name)
    def write(wt):
        if (wt / "projects" / s).exists(): raise Refused(f"there is a project '{s}' already.")
        put(wt / f"projects/{s}/now.md", f"# {name}\n\nWhat: {what}\n\n## Status\n\n_(nothing yet)_\n\n## Open work\n\n_(nothing yet)_\n\n## Working rules\n\n_(none yet)_\n")
    publish(write, "project: " + name); print("Saved: projects/" + s)

def add_file(proj, path):
    p = pathlib.Path(path)
    if not p.is_file(): stop("no file " + path)
    data = p.read_bytes()
    if len(data) > 1_000_000: stop("over 1 MB: it belongs into a repository of its own.")
    def write(wt):
        f = wt / project_dir(wt, proj) / "files" / p.name; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(data)
    publish(write, f"file: {p.name} ({slug(proj)})"); print(f"Saved: projects/{slug(proj)}/files/{p.name}")

OPEN = "Setup: not finished"
def init(name):
    """The first pages of a new palace, in the clone of an empty repository."""
    if git("ls-remote", "origin").stdout.strip(): stop("this repository is not empty. A new palace needs an empty one.")
    src = pathlib.Path(__file__).resolve().parent.parent / "assets" / "memory"
    shutil.copytree(src, HERE, dirs_exist_ok=True)
    put(HERE / "core/identity.md", f"# Who the person is\n\nThe person is called {' '.join(name.split())}.\n\n{OPEN}\n")
    git("checkout", "-q", "-B", "main"); git("add", "-A"); git("commit", "-qm", "palace: a new Opal Palace"); git("push", "-q", "origin", "HEAD:refs/heads/main")
    print(f"The palace stands, for {' '.join(name.split())}. Its setup goes on in the first chat of the talking room.")
def setup_done():
    def write(wt):
        f = wt / "core/identity.md"; s = f.read_text(encoding="utf-8")
        if OPEN not in s: raise Refused("setup is finished already.")
        put(f, s.replace(OPEN, "Set up on " + now().date().isoformat() + "."))
    publish(write, "setup is finished"); print("Setup is finished.")

def main():
    global ARGS, HERE
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    ARGS = sys.argv[1:]
    if not ARGS or ARGS[0] in ("-h", "--help"): print(__doc__); return
    given = opt("--palace"); c = ARGS.pop(0) if ARGS else ""; HERE = locate(given, c == "init")
    try:
        if c == "init": init(ARGS[0])
        elif c == "setup" and ARGS == ["done"]: setup_done()
        elif c == "start":
            wp = opt("--package"); collect(); start(ARGS[0] if ARGS else None, wp)
        elif c == "board":
            collect()
            with tree() as wt: print(board(packages(wt)))
        elif c == "read": read(ARGS[0])
        elif c == "find": find(ARGS)
        elif c == "save":
            proj, who, rep = opt("--in"), by(), opt("--replaces"); save(ARGS[0], ARGS[1], text_in(), proj, who, rep)
        elif c == "file": add_file(ARGS[0], ARGS[1])
        elif c == "project": new_project(ARGS[1], ARGS[2])
        elif c == "package": package(ARGS.pop(0))
        elif c == "private": private(ARGS.pop(0))
        elif c == "pass": lock_cmd(ARGS.pop(0))
        elif c == "tidy": tidy(ARGS.pop(0))
        else: stop("no command '" + c + "'.\n" + __doc__)
    except Refused as e: stop(str(e))
    except IndexError: stop("something is missing in the command.\n" + __doc__)
if __name__ == "__main__":
    main()
