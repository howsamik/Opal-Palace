#!/usr/bin/env python3
"""Opal Palace: the pictures and texts of the setup guide.

  guide.py repo                                    a name for the new memory, and the link that opens GitHub's form filled in
  guide.py card <card> [--repo R] [--link L] [--name N] [--lang sk] [--browser]
                                                   one picture with its window, as HTML for the tool that draws in the chat.
                                                   --browser: Claude has a browser beside the chat and can point at the real button
  guide.py text <card> [--repo R] [--link L] [--name N]    the same in plain text, where nothing can be drawn
  guide.py ring "<words on a button>" [--say "Press here"] JavaScript that draws a ring round that button on the page in the browser
  guide.py instructions talking|worker --repo <owner>/<name> --name "<the person>"      the whole text for a project's instructions

Cards: welcome, memory, access, room, chat; in the new project: hall, passphrase, ready, worker, done; later: open (asks for the passphrase)
"""
import datetime, html, json, pathlib, re, secrets, subprocess, sys
from urllib.parse import quote

STEPS = ["The heart: your memory", "The hall: your room", "The lamps: your first chat", "The wings: the worker room (optional)"]
AT = dict(welcome=0, memory=1, access=1, room=2, chat=3, hall=3, passphrase=3, ready=4, worker=4, done=5)
# The palace itself is drawn by two files of the public repository. jsDelivr delivers them, from one fixed commit, and the browser compares their fingerprints.
ART = "https://cdn.jsdelivr.net/gh/howsamik/Opal-Palace@{commit}/art/"
COMMIT = "84dbfc289cd126aaa697b94ec792c8049cfa0502"
CSS_SUM = "sha384-kD33XyTVHm+aDhnXGbaH490taAAWC1mBN8tfmtAALqa495GzqGizMYkN/Y+vVRay"
JS_SUM = "sha384-gKIPwDeKBE3oBEHOLnkE6kmO8DAWI8Un2e8L7EaWbFT3VHOZB+NuiD3XwvMujz8m"
e = html.escape
NEW = "https://github.com/new?name={}&visibility=private&description=" + quote("The memory of my Opal Palace")

def stop(t): print("NOT DONE: " + t); sys.exit(1)
def new_name(): return "opal-palace-4-" + "".join(secrets.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(6))

# ---- small parts of a picture. Claude has to repeat a card word for word, so they are kept short; their looks are in art/opal.css
def ic(n): return f'<i class="ti {n}" aria-hidden="true"></i>'
def say(label, text, main=False, icon=""):
    return f"<button{' class=m' if main else ''} onclick='sendPrompt({e(json.dumps(text, ensure_ascii=False), quote=True)})'>{icon and ic(icon) + ' '}{e(label)} ↗</button>"
def link(label, url, main=True): return f'<a class="{"m" if main else "l"}" href="{e(url, quote=True)}">{ic("ti-external-link")} {e(label)}</a>'
def scene(at, title, sub, more=""):
    return f'<div id="opal" data-at="{at}" data-title="{e(title, quote=True)}" data-sub="{e(sub, quote=True)}"{more}>{e(title)}. {e(sub)}.</div>'
def win(kind, title, body="", **more):
    """The window over the palace: opal.js draws its frame, and what is in it, around the buttons and fields given here."""
    return f'<div id="win" data-win="{kind}" data-title="{e(title, quote=True)}"' + "".join(f' data-{k}="{e(v, quote=True)}"' for k, v in more.items() if v) + f">{body}</div>"
def page(heard, picture, body):
    url = ART.format(commit=COMMIT)
    return (f'<h2 class="sr-only">{e(heard)}</h2>\n<link rel="stylesheet" href="{url}opal.css" integrity="{CSS_SUM}" crossorigin="anonymous">\n'
            f'<div class="o">{picture}{body}</div>\n<script src="{url}opal.js" integrity="{JS_SUM}" crossorigin="anonymous"></script>')
def buttons(*b): return '<div class="b">' + "".join(b) + "</div>"
def box(icon, title, sub, tone=""):
    return f'<div class="k"{f" style=background:var(--bg-{tone});color:var(--text-{tone})" if tone else ""}>{ic(icon)}<br>{e(title)}<small>{e(sub)}</small></div>'
OTHER = say("It looks different here", "It looks different here than in the picture.", icon="ti-help")

# ---- the cards: (what a screen reader says, title and line in the scene, the window over it, the same in plain lines)
def cards(repo, url, name, lang, browser):
    short = (repo or "opal-palace-4-…").split("/")[-1]; url = url or NEW.format(quote(short)); who = f", {name}" if name else ""
    own = "github.com/new" not in url; d = datetime.date.today(); founded = f"Founded on {d.day} {d:%B %Y}"
    gate = "var n=document.getElementById('who').value.trim();if(n)sendPrompt('Open the gates. Call me '+n+'.');else document.getElementById('err').textContent='Tell me your name first.'"
    mine = '<div class="g">' + box("ti-scale", "“We decided …”", "kept with its reason") + box("ti-lock", "“Keep this private”", "locked with your key") + box("ti-package", "“Make a work package”", "for the wings") + box("ti-list-check", "“What is still open?”", "in any chat") + "</div>"
    def where(title, page, steps, *b, **more): return win("where", title, buttons(*b), page=page, steps="|".join(steps), lang=lang, **more)
    show = lambda t: [say("Show me on the page", t, True, "ti-hand-click")] if browser else []
    make = ["The name is filled in. Leave it as it is.", "Check that Private is chosen.", "Press the green button. That’s all."]
    let = ["Choose Only select repositories.", "Open the list and pick the new one.", "Save, then come back to this chat."]
    hall = ["Give it the name Opal Palace.", "Switch the coordinator off, if you see it.", "Paste the text from below the picture here."]
    wings = ["Give it the name Opal Palace worker.", "Leave the coordinator on.", "Add your memory’s repository.", "Paste the text from below the picture here."]
    first = ["Start a chat in the new project and write this.", "Send it. The palace opens by itself."]
    return dict(
        welcome=("A palace like a castle on a rock, still drawn as a constellation on brushed steel. It is built in four steps: the heart, the hall, the lamps and the wings.", "Welcome to Opal Palace", "A place where Claude remembers you",
            win("card", "What may Claude call you?", '<div class="g">' + box("ti-sparkles", "It remembers", "in every chat") + box("ti-lock", "It is yours", "private, in your own hands") + box("ti-hammer", "It builds", "while you do something else") + "</div>"
            + f'<div class="b"><input class="name" id="who" aria-label="Your name" aria-describedby="err" placeholder="Your name" value="{e(name or "", quote=True)}" oninput="document.getElementById(\'err\').textContent=\'\'" onkeydown="if(event.key===\'Enter\')this.nextElementSibling.click()"><button class=m onclick="{gate}">Open the gates ↗</button><span class="err" id="err" aria-live="polite"></span></div>', lang=lang),
            ["It remembers, in every chat. It is yours: private, in your own hands. It builds, while you do something else.", "Tell me your name, and we open the gates."]),
        memory=("GitHub's page for a new repository, already filled in: the name, private, and nothing added. One button is left: Create repository.", "First, its heart", "Your memory: private, and only yours",
            where("One page on GitHub", "new", make, *show(f"Open the page beside this chat and show me where to press, for {short}."), link("Open the page, filled in", url, not browser), say("It is created", f"It is created. Connect {short} with write access and put the first pages into it.", icon="ti-check"),
                say("Do it for me", f"Open the page in my browser and create {short} for me."), say("I have no GitHub account", "I have no GitHub account yet."), OTHER, repo=short),
            [f"1. Open {url}", f"2. Check: the name is {short}, Private is chosen, nothing else is added", "3. Press Create repository", f"Say: it is created, connect {short} with write access"]),
        access=("GitHub asks which repositories Claude may use. Choose the new one and save.", "One door to unlock", "GitHub asks whether Claude may come in",
            where("Let Claude in, to this one repository", "access", let, *(show(f"Open the page beside this chat and show me where to press, so that Claude may use {short}.") if own else []), *([link("Open the page", url, not browser)] if own else []), say("Done, try again", f"Done. Try again to connect {short} with write access.", not own, "ti-check"), OTHER, repo=short),
            [*([f"1. Open {url}"] if own else []), f"Choose Only select repositories and pick {short}, then Save", "Say: done, try again"]),
        room=("Claude's page for a new project: the name is Opal Palace, the project coordinator is off, and the prepared text goes into the instructions.", "The heart is set. Now the hall", "The room where you talk",
            where("A new project in Claude", "room", hall, link("Open Projects", "https://claude.ai/projects"), say("The hall stands", "Done. The project exists and the text is in its instructions.", icon="ti-check"), OTHER),
            ["1. In Claude, open Projects and create a new project named: Opal Palace", "2. If you see the switch Project coordinator, turn it off", "3. Open the project's instructions and paste the whole text", "Say: done"]),
        chat=("Inside the new project, a new chat starts with the message: set up the palace.", "The hall stands. Step inside", "Light its lamps with your first chat",
            where("Your first chat in the hall", "chat", first, say("I am inside", "The palace opened in the new project.", True, "ti-door-enter"), say("It did not open", "It did not open there. Help me find out why.", icon="ti-alert-triangle")),
            ["1. Open the project Opal Palace and start a new chat", "2. Send: Set up the palace.", "The palace opens by itself, and setup goes on there"]),
        hall=("The hall of the palace stands, its lamps are still dark.", f"Welcome to your hall{who}", "A few questions, and its lamps are lit",
            win("card", "Shall we light the lamps?", buttons(say("Light the first lamp", "Light the first lamp. Ask me the first question.", True, "ti-flame"), say("I have a handover", "I have a handover from another memory. Tell me how to give it to you.", icon="ti-file-import"), say("Later", "Not now. Leave the setup for later.")), lang=lang),
            ["Say: light the first lamp   or: I have a handover   or: later"]),
        passphrase=("A window for the passphrase: at least 20 letters and digits, typed twice, written on paper first. If it is lost, private lines are lost.", "The key to your secrets", "Chosen once, known only to you",
            win("key", "Choose your passphrase", lang=lang),
            ["Write it on paper first. 20 letters or more. Not a password you use elsewhere. If it is lost, private lines are lost for good.", "Then type it here   or say: not now"]),
        ready=("The lamps of the palace are lit. Examples of what to say: we decided, keep this private, make a work package, what is still open.", f"Welcome home{who}", founded,
            win("card", "What you can say now", mine + buttons(say("Add the wings", "Help me make the worker room.", True, "ti-hammer"), say("I have a handover", "I have a handover from another memory. Tell me how to give it to you.", icon="ti-file-import"), say("That is all", "That is all for now.")), lang=lang),
            ["You can say: we decided … | keep this private: … | make a work package that … | what is still open?", "Next, if you like: the wings (the worker room), or a handover from another memory"]),
        worker=("Claude's page for a second project: the name is Opal Palace worker, the project coordinator is on, the memory's repository is added, and the prepared text goes into the instructions.", "Add the wings", "A second room, where threads work for you",
            where("A second project in Claude", "worker", wings, link("Open Projects", "https://claude.ai/projects"), say("The wings stand", "Done. The worker room exists.", icon="ti-check"), OTHER, repo=short),
            ["1. In Claude, create a second project named: Opal Palace worker", "2. Leave the switch Project coordinator on", f"3. Under Context, add the repository {short}", "4. Open its settings and paste the whole text into the instructions", "Say: done"]),
        done=("The whole palace is finished, with light in every window.", f"The palace is complete{who}", founded, win("card", "What you can say now", mine, lang=lang),
            ["The palace is complete.", "You can say: we decided … | keep this private: … | make a work package that … | what is still open?"]))

def ask(palace):
    """The line that the window needs: palace.py makes it, for this one answer."""
    r = subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve().parents[2] / "opal/scripts/palace.py"), *(["--palace", palace] if palace else []), "pass", "ask"], capture_output=True, text=True)
    if r.returncode: print(r.stdout.strip() or r.stderr.strip()[-300:]); sys.exit(1)
    return r.stdout.strip()

RING = """(function(want,say){var d=document,o=d.getElementById('opal-ring');if(o)o.remove();if(!want)return 'gone';
function n(s){return (s||'').replace(/\\s+/g,' ').trim().toLowerCase()}function f(x){return n(x.innerText||x.value||x.getAttribute('aria-label')||x.placeholder)}
var w=n(want),a=[].filter.call(d.querySelectorAll('button,a,label,summary,input,[role=button],[role=radio],[role=switch],[role=menuitem],[role=option]'),function(x){return x.getClientRects().length&&f(x).indexOf(w)>=0});
function rank(x){var t=f(x);return t===w?0:t.indexOf(w)===0?1:2}a.sort(function(x,y){return rank(x)-rank(y)});
var e=a.find(function(x){x.scrollIntoView({block:'center',inline:'nearest'});var b=x.getBoundingClientRect(),h=d.elementFromPoint(b.left+b.width/2,b.top+b.height/2);return b.width>3&&h&&(x.contains(h)||h.contains(x)&&h!==d.body&&h!==d.documentElement)});if(!e)return 'NOT FOUND: '+want;
var r=d.createElement('div'),l=d.createElement('div');r.id='opal-ring';r.setAttribute('aria-hidden','true');
r.style.cssText='position:fixed;z-index:2147483647;pointer-events:none;border-radius:12px;border:3px solid #7f96ff;box-shadow:0 0 0 9999px rgba(20,28,38,.42),0 0 0 6px rgba(143,223,230,.35),0 0 26px 6px rgba(169,182,255,.85);transition:all .15s';
l.textContent=say;l.style.cssText='position:absolute;right:-3px;top:calc(100% + 14px);width:max-content;max-width:280px;background:#3e4a57;color:#fff;font:500 15px/1.4 system-ui;padding:9px 14px;border-radius:10px';r.appendChild(l);d.body.appendChild(r);
var i=setInterval(p,90);function stop(){clearInterval(i);r.remove()}function p(){if(!e.isConnected||!r.isConnected||!e.getClientRects().length)return stop();var b=e.getBoundingClientRect(),up=b.bottom+80>innerHeight;r.style.left=b.left-8+'px';r.style.top=b.top-8+'px';r.style.width=b.width+16+'px';r.style.height=b.height+16+'px';l.style.top=up?'auto':'calc(100% + 14px)';l.style.bottom=up?'calc(100% + 14px)':'auto';if(b.right<300){l.style.right='auto';l.style.left='-3px'}}
p();e.addEventListener('click',stop,{once:true});return 'The ring is on: '+f(e).slice(0,60)})(%s,%s)"""

def main():
    a = sys.argv[1:]
    def opt(k):
        if k not in a: return None
        i = a.index(k)
        if i + 1 >= len(a): stop(k + " needs a value.")
        v = a[i + 1]; del a[i:i + 2]; return v
    repo, url, name, lang, why, palace, words = opt("--repo"), opt("--link"), opt("--name"), opt("--lang"), opt("--why"), opt("--palace"), opt("--say")
    browser = "--browser" in a; a = [x for x in a if x != "--browser"]
    if repo and not re.fullmatch(r"([A-Za-z0-9-]+/)?[A-Za-z0-9._-]{1,100}", repo): stop("that is not the name of a repository.")
    if url and not url.startswith(("https://github.com/", "https://claude.ai/")): stop("a card links only to github.com and claude.ai.")
    c = a[0] if a else ""
    if c == "repo": n = new_name(); print(f"name: {n}\nlink: {NEW.format(n)}")
    elif c == "ring" and len(a) > 1: print(RING.replace("%s,%s", json.dumps(a[1], ensure_ascii=False) + "," + json.dumps(words or "Press here", ensure_ascii=False)))
    elif a[:2] == ["card", "open"]: print(page("A window for the passphrase.", "", win("open", "Your passphrase", line=ask(palace), why=why, lang=lang)))
    elif a[:2] == ["text", "open"]: print("Ask for the passphrase in one plain line. The next message is the attempt: it goes to pass check.")
    elif c in ("card", "text") and len(a) > 1:
        cs = cards(repo, url, ' '.join((name or '').split())[:40], lang, browser)
        if a[1] not in cs: stop("the cards are " + ", ".join(cs) + ", open")
        heard, title, sub, body, lines = cs[a[1]]; at = AT[a[1]]
        if c == "card": print(page(heard, scene(at, title, sub, ' data-scene="key"' if a[1] == "passphrase" else ' data-feast="1"' if a[1] == "ready" else ""), body))
        else: print(f"{title}\n{sub}\n\n" + "\n".join(("[x] " if i < at else "[>] " if i == at else "[ ] ") + s for i, s in enumerate(STEPS, 1)) + "\n\n" + "\n".join(lines))
    elif c == "instructions" and len(a) > 1 and a[1] in ("talking", "worker"):
        if not repo or "/" not in repo or not name: stop("this needs --repo <owner>/<name> and --name.")
        t = (pathlib.Path(__file__).resolve().parents[2] / "opal/references/rooms.md").read_text(encoding="utf-8")
        block = next(b for b in re.findall(r"(?s)```\n(.*?)\n```", t) if f"Opal Palace room: {a[1]}" in b)
        print(block.replace("<your GitHub name>/<your repository>", repo).replace("<your name>", " ".join(name.split())))
    else: print(__doc__)
if __name__ == "__main__": main()
