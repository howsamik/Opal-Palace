#!/usr/bin/env python3
"""Opal Palace: the pictures and texts of the setup guide.

  guide.py repo                                    a name for the new memory, and the link that opens GitHub's form filled in
  guide.py card <card> [--repo R] [--link L] [--name N]    one picture, as HTML for the tool that draws in the chat
  guide.py text <card> [--repo R] [--link L] [--name N]    the same in plain text, where nothing can be drawn
  guide.py instructions talking|worker --repo <owner>/<name> --name "<the person>"      the whole text for a project's instructions

Cards: welcome, memory, access, room, chat; in the new project: hall, passphrase, ready, worker, done
"""
import datetime, html, json, pathlib, re, secrets, sys
from urllib.parse import quote

STEPS = ["The heart: your memory", "The hall: your room", "The lamps: your first chat", "The towers: the worker room (optional)"]
AT = dict(welcome=0, memory=1, access=1, room=2, chat=3, hall=3, passphrase=3, ready=4, worker=4, done=5)
# The palace itself is drawn by two files of the public repository. jsDelivr delivers them, from one fixed commit, and the browser compares their fingerprints.
ART = "https://cdn.jsdelivr.net/gh/howsamik/Opal-Palace@{commit}/art/"
COMMIT = "c1892f79dafab6047cd4a915afefe7a69ab9212c"
CSS_SUM = "sha384-PXfsLVHMMiHHwdM8qGdJrel4dl0YFQYFYSFYFN1DY//WRlfrFFICLUIQDRF2m5b0"
JS_SUM = "sha384-ccMDmxUd8IKAG7IT8+YVBpT/d8KmDVoCPYT8mlN5c9A1BQvLlCDbOr+n9dBnPrnT"
e = html.escape
NEW = "https://github.com/new?name={}&visibility=private&description=" + quote("The memory of my Opal Palace")

def stop(t): print("NOT DONE: " + t); sys.exit(1)
def new_name(): return "opal-palace-4-" + "".join(secrets.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(6))

# ---- small parts of a picture. Claude has to repeat a card word for word, so they are kept short; their looks are in art/opal.css
def ic(n): return f'<i class="ti {n}" aria-hidden="true"></i>'
def say(label, text, main=False, icon=""):
    return f"<button{' class=m' if main else ''} onclick='sendPrompt({e(json.dumps(text, ensure_ascii=False), quote=True)})'>{icon and ic(icon) + ' '}{e(label)} ↗</button>"
def link(label, url): return f'<a class="m" href="{e(url, quote=True)}">{ic("ti-external-link")} {e(label)}</a>'
def num(n): return f'<span class="n">{n}</span>'
def scene(at, title, sub, more=""):
    return f'<div id="opal" data-at="{at}" data-title="{e(title, quote=True)}" data-sub="{e(sub, quote=True)}"{more}>{e(title)}. {e(sub)}.</div>'
def page(heard, at, title, sub, body, more=""):
    url = ART.format(commit=COMMIT)
    return (f'<h2 class="sr-only">{e(heard)}</h2>\n<link rel="stylesheet" href="{url}opal.css" integrity="{CSS_SUM}" crossorigin="anonymous">\n'
            f'<div class="o">{scene(at, title, sub, more)}{body}</div>\n<script src="{url}opal.js" integrity="{JS_SUM}" crossorigin="anonymous"></script>')
def window(address, body): return f'<div class="w"><div class="s"><small>{ic("ti-browser")} {e(address)}</small>{body}</div></div>'
def field(label, value, n, mono=False): return f'<div class="r">{num(n)}<div style="flex:1;min-width:0"><small>{e(label)}</small><div class="f"{" style=font-family:var(--font-mono)" if mono else ""}>{e(value)}</div></div></div>'
def row(n, icon, text, note=""): return f'<div class="r">{num(n)}{ic(icon)}<span>{e(text)} <span style="color:var(--text-secondary)">{e(note)}</span></span></div>'
def press(n, label): return f'<div class="r" style="justify-content:flex-end">{num(n)}<span style="background:var(--fill-success);color:var(--on-success);border-radius:var(--radius);padding:7px 14px">{e(label)}</span></div>'
def buttons(*b): return '<div class="b">' + "".join(b) + "</div>"
def box(icon, title, sub, tone=""):
    return f'<div class="k"{f" style=background:var(--bg-{tone});color:var(--text-{tone})" if tone else ""}>{ic(icon)}<br>{e(title)}<small>{e(sub)}</small></div>'
OTHER = say("It looks different here", "It looks different here than in the picture.", icon="ti-help")

# ---- the cards: (what a screen reader says, title and line in the scene, the picture below it, the same in plain lines)
def cards(repo, url, name):
    short = (repo or "opal-palace-4-…").split("/")[-1]; url = url or NEW.format(quote(short)); who = f", {name}" if name else ""
    own = "github.com/new" not in url; d = datetime.date.today(); founded = f"Founded on {d.day} {d:%B %Y}"
    gate = "var n=document.getElementById('who').value.trim();if(n)sendPrompt('Open the gates. Call me '+n+'.');else document.getElementById('err').textContent='Tell me your name first.'"
    mine = '<div class="g">' + box("ti-scale", "“We decided …”", "kept with its reason") + box("ti-lock", "“Keep this private”", "locked with your key") + box("ti-package", "“Make a work package”", "for the towers") + box("ti-list-check", "“What is still open?”", "in any chat") + "</div>"
    return dict(
        welcome=("A palace drawn as a constellation in the night sky. It is built in four steps: the heart, the hall, the lamps and the towers.", "Welcome to Opal Palace", "A place where Claude remembers you",
            '<div class="g">' + box("ti-sparkles", "It remembers", "in every chat") + box("ti-lock", "It is yours", "private, in your own hands") + box("ti-hammer", "It builds", "while you do something else") + "</div>"
            + f'<div class="b"><input class="name" id="who" aria-label="Your name" aria-describedby="err" placeholder="What shall Claude call you?" value="{e(name or "", quote=True)}" oninput="document.getElementById(\'err\').textContent=\'\'"><button class=m onclick="{gate}">Open the gates ↗</button><div class="err" id="err" aria-live="polite"></div></div>',
            ["It remembers, in every chat. It is yours: private, in your own hands. It builds, while you do something else.", "Tell me your name, and we open the gates."]),
        memory=("GitHub's page for a new repository, already filled in: the name, private, and nothing added. One button is left: Create repository.", "First, its heart", "Your memory: private, and only yours",
            window("github.com/new", field("Repository name", short, 1, True) + row(2, "ti-lock", "Private", "is chosen") + row(3, "ti-square", "README, .gitignore, licence", "stay empty") + press(4, "Create repository"))
            + buttons(link("Open this page, filled in", url), say("It is created", f"It is created. Connect {short} with write access and put the first pages into it.", icon="ti-check"), say("Do it for me", f"Open the page in my browser and create {short} for me: private and empty. You may press the button.", icon="ti-wand"), say("I have no GitHub account", "I have no GitHub account yet. Help me with that first."), OTHER),
            [f"1. Open {url}", f"2. Check: the name is {short}, Private is chosen, nothing else is added", "3. Press Create repository", f"Say: it is created, connect {short} with write access"]),
        access=("GitHub asks which repositories Claude may use. Choose the new one and save.", "One door to unlock", "GitHub asks whether Claude may come in",
            window("github.com", row(1, "ti-circle-dot", "Only select repositories", "and pick the new one below") + field("Select repositories", short, 2, True) + press(3, "Save"))
            + buttons(*([link("Open this page", url)] if own else []), say("Done, try again", f"Done. Try again to connect {short} with write access.", not own, "ti-check"), OTHER),
            [*([f"1. Open {url}"] if own else []), f"Choose Only select repositories and pick {short}, then Save", "Say: done, try again"]),
        room=("Claude's page for a new project: the name is Opal Palace, the project coordinator is off, and the prepared text goes into the instructions.", "Its heart is beating. Now the hall", "The room where you talk",
            window("claude.ai  ·  Projects", field("Name", "Opal Palace", 1) + row(2, "ti-toggle-left", "Project coordinator", "off, if you see it") + field("Instructions", "Opal Palace memory: …   (paste the whole text)", 3))
            + buttons(link("Open Projects", "https://claude.ai/projects"), say("The hall stands", "Done. The project exists and the text is in its instructions.", icon="ti-check"), OTHER),
            ["1. In Claude, open Projects and create a new project named: Opal Palace", "2. If you see the switch Project coordinator, turn it off", "3. Open the project's instructions and paste the whole text", "Say: done"]),
        chat=("Inside the new project, a new chat starts with the message: slash opal, set up the palace.", "The hall stands. Go in and light the lamps", "Your first chat, in the new project",
            window("claude.ai  ·  Opal Palace", '<div class="r">' + num(1) + '<div class="f"><span style="color:var(--text-accent)">/opal</span> Set up the palace.</div>' + num(2) + ic("ti-arrow-up") + "</div>")
            + buttons(say("I am inside", "The palace opened in the new project.", True, "ti-door-enter"), say("The door is stuck", "It did not open there. Help me find out why.", icon="ti-alert-triangle")),
            ["1. Open the project Opal Palace and start a new chat", "2. Send: /opal Set up the palace.", "Setup goes on there"]),
        hall=("The hall of the palace stands, its lamps are still dark.", f"Welcome to your hall{who}", "A few questions, and the lamps are lit",
            buttons(say("Light the first lamp", "Light the first lamp. Ask me the first question.", True, "ti-flame"), say("I have a handover", "I have a handover from another memory. Tell me how to give it to you.", icon="ti-file-import"), say("Later", "Not now. Go on with this another time.")),
            ["Say: light the first lamp   or: I have a handover   or: later"]),
        passphrase=("The passphrase locks private lines. Write it on paper first: at least 20 letters and digits, not a password you use elsewhere. If it is lost, private lines are lost.", "The key to your secrets", "Chosen once, known only to you",
            '<div class="g">' + box("ti-pencil", "Write it on paper", "before you type it", "warning") + box("ti-ruler-2", "20 letters or more", "a short sentence is fine") + box("ti-key-off", "Not a password", "that you use elsewhere") + box("ti-alert-triangle", "Lost is lost", "nobody can recover it", "danger") + "</div>"
            + buttons(say("I have written it down", "I have written the passphrase down. Ask me for it.", True, "ti-check"), say("Not now", "I do not want a passphrase now.")),
            ["Write it on paper first. 20 letters or more. Not a password you use elsewhere. If it is lost, private lines are lost for good.", "Say: written down   or: not now"]),
        ready=("The lamps of the palace are lit. Examples of what to say: we decided, keep this private, make a work package, what is still open.", f"Welcome home{who}", founded,
            mine + buttons(say("Raise the towers", "Help me make the worker room.", True, "ti-hammer"), say("I have a handover", "I have a handover from another memory. Tell me how to give it to you.", icon="ti-file-import"), say("That is all", "That is all for now.")),
            ["You can say: we decided … | keep this private: … | make a work package that … | what is still open?", "Next, if you like: the towers (the worker room), or a handover from another memory"]),
        worker=("Claude's page for a second project: the name is Opal Palace worker, the project coordinator is on, the memory's repository is added, and the prepared text goes into the instructions.", "Raise the towers", "A second room, where threads work for you",
            window("claude.ai  ·  Projects", field("Name", "Opal Palace worker", 1) + row(2, "ti-toggle-right", "Project coordinator", "on") + field("Context: GitHub repository", short, 3, True) + field("Instructions", "Opal Palace memory: …   (paste the whole text)", 4))
            + buttons(link("Open Projects", "https://claude.ai/projects"), say("The towers stand", "Done. The worker room exists.", icon="ti-check"), OTHER),
            ["1. In Claude, create a second project named: Opal Palace worker", "2. Leave the switch Project coordinator on", f"3. Under Context, add the repository {short}", "4. Open its settings and paste the whole text into the instructions", "Say: done"]),
        done=("The whole palace is finished and lit, with fireworks above it.", f"The palace is complete{who}", founded, mine,
            ["The palace is complete.", "You can say: we decided … | keep this private: … | make a work package that … | what is still open?"]))


def main():
    a = sys.argv[1:]
    def opt(k):
        if k not in a: return None
        i = a.index(k)
        if i + 1 >= len(a): stop(k + " needs a value.")
        v = a[i + 1]; del a[i:i + 2]; return v
    repo, url, name = opt("--repo"), opt("--link"), opt("--name")
    if repo and not re.fullmatch(r"([A-Za-z0-9-]+/)?[A-Za-z0-9._-]{1,100}", repo): stop("that is not the name of a repository.")
    if url and not url.startswith(("https://github.com/", "https://claude.ai/")): stop("a card links only to github.com and claude.ai.")
    c = a[0] if a else ""
    if c == "repo": n = new_name(); print(f"name: {n}\nlink: {NEW.format(n)}")
    elif c in ("card", "text") and len(a) > 1:
        cs = cards(repo, url, ' '.join((name or '').split())[:40])
        if a[1] not in cs: stop("the cards are " + ", ".join(cs))
        heard, title, sub, body, lines = cs[a[1]]; at = AT[a[1]]
        if c == "card": print(page(heard, at, title, sub, body, ' data-scene="key"' if a[1] == "passphrase" else ' data-feast="1"' if a[1] == "ready" else ""))
        else: print(f"{title}\n{sub}\n\n" + "\n".join(("[x] " if i < at else "[>] " if i == at else "[ ] ") + s for i, s in enumerate(STEPS, 1)) + "\n\n" + "\n".join(lines))
    elif c == "instructions" and len(a) > 1 and a[1] in ("talking", "worker"):
        if not repo or "/" not in repo or not name: stop("this needs --repo <owner>/<name> and --name.")
        t = (pathlib.Path(__file__).resolve().parents[2] / "opal/references/rooms.md").read_text(encoding="utf-8")
        block = next(b for b in re.findall(r"(?s)```\n(.*?)\n```", t) if f"Opal Palace room: {a[1]}" in b)
        print(block.replace("<your GitHub name>/<your repository>", repo).replace("<your name>", " ".join(name.split())))
    else: print(__doc__)
if __name__ == "__main__": main()
