#!/usr/bin/env python3
"""Opal Palace: the pictures and texts of the setup guide.

  guide.py repo                                    a name for the new memory, and the link that opens GitHub's form filled in
  guide.py card <card> [--repo R] [--link L]       one picture, as HTML for the tool that draws in the chat
  guide.py text <card> [--repo R] [--link L]       the same in plain text, where nothing can be drawn
  guide.py instructions talking|worker --repo <owner>/<name> --name "<the person>"      the whole text for a project's instructions

Cards: welcome, memory, access, room, chat, passphrase, ready, worker
"""
import html, json, pathlib, re, secrets, sys
from urllib.parse import quote

STEPS = ["Memory", "Room", "First chat", "Worker room"]
AT = dict(welcome=0, memory=1, access=1, room=2, chat=3, passphrase=3, ready=4, worker=4)
e = html.escape
NEW = "https://github.com/new?name={}&visibility=private&description=" + quote("The memory of my Opal Palace")

def stop(t): print("NOT DONE: " + t); sys.exit(1)
def new_name(): return "opal-palace-4-" + "".join(secrets.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(6))

# ---- small parts of a picture. Claude has to repeat a card word for word, so they are kept short
STYLE = """<style>
.o i{font-size:18px;vertical-align:-3px}.o .r,.o .b,.o .g{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.o .r{flex-wrap:nowrap;font-size:14px}.o .b{margin-top:16px}.o .g{align-items:stretch}
.o .p{display:flex;margin-bottom:16px;text-align:center;font-size:12px;color:var(--text-secondary)}.o .p div{flex:1}.o .p b,.o .n{display:inline-flex;align-items:center;justify-content:center;border-radius:50%;font-weight:500}
.o .p b{width:26px;height:26px;margin-bottom:4px;background:var(--bg-neutral)}.o .p .d b{background:var(--bg-success);color:var(--text-success)}.o .p .h{color:var(--text-primary)}.o .n,.o .p .h b{background:var(--fill-accent);color:var(--on-accent)}
.o .n{flex:none;width:22px;height:22px;font-size:12px}.o .w{background:var(--bg-neutral);border-radius:12px;padding:14px}.o .s{background:var(--surface-2);border:0.5px solid var(--border);border-radius:12px;padding:14px;display:grid;gap:14px}
.o small{font-size:12px;color:var(--text-secondary);display:block}.o .f{flex:1;min-width:0;border:0.5px solid var(--border-strong);border-radius:var(--radius);padding:7px 10px;overflow-wrap:anywhere}
.o .k{flex:1;min-width:130px;border-radius:12px;padding:12px;text-align:center;font-size:14px;background:var(--bg-neutral)}.o .m{background:var(--fill-primary);color:var(--on-primary)}.o a.m{border-radius:var(--radius);padding:8px 14px;font-size:14px;text-decoration:none}
</style>"""
def ic(n): return f'<i class="ti {n}" aria-hidden="true"></i>'
def say(label, text, main=False, icon=""):
    return f"<button{' class=m' if main else ''} onclick='sendPrompt({e(json.dumps(text, ensure_ascii=False), quote=True)})'>{icon and ic(icon) + ' '}{e(label)} ↗</button>"
def link(label, url): return f'<a class="m" href="{e(url, quote=True)}">{ic("ti-external-link")} {e(label)}</a>'
def num(n): return f'<span class="n">{n}</span>'
def progress(at):
    return '<div class="p">' + "".join(f'<div class="{"d" if i < at else "h" if i == at else ""}"><b>{ic("ti-check") if i < at else i}</b><br>{s}{" (optional)" if i == 4 else ""}</div>' for i, s in enumerate(STEPS, 1)) + "</div>"
def window(address, body): return f'<div class="w"><div class="s"><small>{ic("ti-browser")} {e(address)}</small>{body}</div></div>'
def field(label, value, n, mono=False): return f'<div class="r">{num(n)}<div style="flex:1;min-width:0"><small>{e(label)}</small><div class="f"{" style=font-family:var(--font-mono)" if mono else ""}>{e(value)}</div></div></div>'
def row(n, icon, text, note=""): return f'<div class="r">{num(n)}{ic(icon)}<span>{e(text)} <span style="color:var(--text-secondary)">{e(note)}</span></span></div>'
def press(n, label): return f'<div class="r" style="justify-content:flex-end">{num(n)}<span style="background:var(--fill-success);color:var(--on-success);border-radius:var(--radius);padding:7px 14px">{e(label)}</span></div>'
def buttons(*b): return '<div class="b">' + "".join(b) + "</div>"
def box(icon, title, sub, tone=""):
    return f'<div class="k"{f" style=background:var(--bg-{tone});color:var(--text-{tone})" if tone else ""}>{ic(icon)}<br>{e(title)}<small>{e(sub)}</small></div>'
ARROW = '<span style="align-self:center">' + ic("ti-arrows-left-right") + "</span>"
OTHER = say("It looks different here", "It looks different here than in the picture.", icon="ti-help")

# ---- the cards: (what a screen reader says, the picture, the same in plain lines)
def cards(repo, url):
    short = (repo or "opal-palace-4-…").split("/")[-1]; url = url or NEW.format(quote(short))
    return dict(
        welcome=("Opal Palace has three parts: a talking room and a worker room in Claude, and between them your memory on GitHub. Setup has four steps, the last one optional.",
            '<div class="g">' + box("ti-messages", "Talking room", "you talk here", "accent") + ARROW + box("ti-lock", "Your memory", "private, on GitHub", "success") + ARROW + box("ti-hammer", "Worker room", "threads work here", "accent") + "</div>"
            + buttons(say("Start", "Start the setup.", True, "ti-player-play"), say("What is private?", "Before we start: what exactly is private, and who can read what?", icon="ti-lock"), say("I have no GitHub account", "I have no GitHub account yet. Help me with that first.")),
            ["Talking room (you talk here)  <->  Your memory (private, on GitHub)  <->  Worker room (threads work here)", "Say: start"]),
        memory=("GitHub's page for a new repository, already filled in: the name, private, and nothing added. One button is left: Create repository.",
            window("github.com/new", field("Repository name", short, 1, True) + row(2, "ti-lock", "Private", "is chosen") + row(3, "ti-square", "README, .gitignore, licence", "stay empty") + press(4, "Create repository"))
            + buttons(link("Open this page, filled in", url), say("Done, connect it", f"Done. Connect {short} with write access and put the first pages into it.", icon="ti-check"), say("Do it for me", f"Open the page in my browser and create {short} for me: private and empty. You may press the button.", icon="ti-wand"), OTHER),
            [f"1. Open {url}", f"2. Check: the name is {short}, Private is chosen, nothing else is added", "3. Press Create repository", f"Say: done, connect {short} with write access"]),
        access=("GitHub asks which repositories Claude may use. Choose the new one, or all, and confirm.",
            window("github.com", row(1, "ti-circle-dot", "Only select repositories", "and pick the new one below") + field("Select repositories", short, 2, True) + press(3, "Save"))
            + buttons(*([link("Open this page", url)] if url and "github.com/new" not in url else []), say("Done, try again", f"Done. Try again to connect {short} with write access.", True, "ti-check"), OTHER),
            [*([f"1. Open {url}"] if url and "github.com/new" not in url else []), f"Choose Only select repositories and pick {short}, then Save", "Say: done, try again"]),
        room=("Claude's page for a new project: the name is Opal Palace, the project coordinator is off, and the prepared text goes into the instructions.",
            window("claude.ai  ·  Projects", field("Name", "Opal Palace", 1) + row(2, "ti-toggle-left", "Project coordinator", "off, if you see it") + field("Instructions", "Opal Palace memory: …   (paste the whole text)", 3))
            + buttons(link("Open Projects", "https://claude.ai/projects"), say("Done", "Done. The project exists and the text is in its instructions.", icon="ti-check"), OTHER),
            ["1. In Claude, open Projects and create a new project named: Opal Palace", "2. If you see the switch Project coordinator, turn it off", "3. Open the project's instructions and paste the whole text", "Say: done"]),
        chat=("Inside the new project, a new chat starts with the message: slash opal, set up the palace.",
            window("claude.ai  ·  Opal Palace", '<div class="r">' + num(1) + '<div class="f"><span style="color:var(--text-accent)">/opal</span> Set up the palace.</div>' + num(2) + ic("ti-arrow-up") + "</div>")
            + buttons(say("It opened", "The palace opened in the new project.", True, "ti-check"), say("It did not open", "It did not open there. Help me find out why.", icon="ti-alert-triangle")),
            ["1. Open the project Opal Palace and start a new chat", "2. Send: /opal Set up the palace.", "Setup goes on there"]),
        passphrase=("The passphrase locks private lines. Write it on paper first: at least 20 letters and digits, not a password you use elsewhere. If it is lost, private lines are lost.",
            '<div class="g">' + box("ti-pencil", "Write it on paper", "before you type it", "warning") + box("ti-ruler-2", "20 letters or more", "a short sentence is fine") + box("ti-key-off", "Not a password", "that you use elsewhere") + box("ti-alert-triangle", "Lost is lost", "nobody can recover it", "danger") + "</div>"
            + buttons(say("I have written it down", "I have written the passphrase down. Ask me for it.", True, "ti-check"), say("Not now", "I do not want a passphrase now.")),
            ["Write it on paper first. 20 letters or more. Not a password you use elsewhere. If it is lost, private lines are lost for good.", "Say: written down   or: not now"]),
        ready=("Your palace is ready. Examples of what to say: we decided, keep this private, make a work package, what is still open.",
            '<div class="g">' + box("ti-scale", "“We decided …”", "kept with its reason") + box("ti-lock", "“Keep this private”", "locked with your phrase") + box("ti-package", "“Make a work package”", "for the worker room") + box("ti-list-check", "“What is still open?”", "in any chat") + "</div>"
            + buttons(say("Make the worker room", "Help me make the worker room.", True, "ti-hammer"), say("I have a handover", "I have a handover from another memory. Tell me how to give it to you.", icon="ti-file-import"), say("That is all", "That is all for now.")),
            ["You can say: we decided … | keep this private: … | make a work package that … | what is still open?", "Next, if you like: the worker room, or a handover from another memory"]),
        worker=("Claude's page for a second project: the name is Opal Palace worker, the project coordinator is on, the memory's repository is added, and the prepared text goes into the instructions.",
            window("claude.ai  ·  Projects", field("Name", "Opal Palace worker", 1) + row(2, "ti-toggle-right", "Project coordinator", "on") + field("Context: GitHub repository", short, 3, True) + field("Instructions", "Opal Palace memory: …   (paste the whole text)", 4))
            + buttons(link("Open Projects", "https://claude.ai/projects"), say("Done", "Done. The worker room exists.", icon="ti-check"), OTHER),
            ["1. In Claude, create a second project named: Opal Palace worker", "2. Leave the switch Project coordinator on", f"3. Under Context, add the repository {short}", "4. Open its settings and paste the whole text into the instructions", "Say: done"]))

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
        cs = cards(repo, url)
        if a[1] not in cs: stop("the cards are " + ", ".join(cs))
        heard, picture, lines = cs[a[1]]; at = AT[a[1]]
        if c == "card": print(f'<h2 class="sr-only">{e(heard)}</h2>\n{STYLE}\n<div class="o" style="padding:8px 0">{progress(at)}{picture}</div>')
        else: print("   ".join(("[x] " if i < at else "[>] " if i == at else "[ ] ") + s for i, s in enumerate(STEPS, 1)) + "\n\n" + "\n".join(lines))
    elif c == "instructions" and len(a) > 1 and a[1] in ("talking", "worker"):
        if not repo or "/" not in repo or not name: stop("this needs --repo <owner>/<name> and --name.")
        t = (pathlib.Path(__file__).resolve().parents[2] / "opal/references/rooms.md").read_text(encoding="utf-8")
        block = next(b for b in re.findall(r"(?s)```\n(.*?)\n```", t) if f"Opal Palace room: {a[1]}" in b)
        print(block.replace("<your GitHub name>/<your repository>", repo).replace("<your name>", " ".join(name.split())))
    else: print(__doc__)
if __name__ == "__main__": main()
