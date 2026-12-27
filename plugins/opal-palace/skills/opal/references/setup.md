# A new palace

Go through this in order, one step at a time, in plain words. The person may skip any step after the second.

1. **Look at the repository** named in the project instructions. It must be **private**: if it is public, stop and say so, and save nothing. Connect and clone it. If it holds no `opal.json` and is empty, run `init` inside the clone. If it holds something else, stop and ask for an empty one.
2. **Name and work.** Ask what to call them and what they are working on. Save the name with `save fact`, how they like replies with `save preference`, and each piece of work with `project new "<Name>" "<what it is, in one line>"`.
3. **The passphrase**, which locks private lines. **Warn them before they type it:** it must have at least 20 letters and digits (capitals, spaces and punctuation do not count), it must not be a password they use elsewhere, and if it is forgotten, the private lines are lost for good, so they write it down away from the computer first. They type it, and it goes to `pass set` on standard input. Never repeat it. Afterwards say that it now stands in this chat's history, so deleting this chat later is sensible. Without a passphrase, private lines cannot be saved, and the requests that wait for it are refused.
4. **A handover**, if they bring one from another memory or project: save it as single entries, each in words that stand alone. Decisions with their reasons go into `decision`, everything else into `note` or `fact`. Then name in one line what you left out and why.
5. **The worker room**, if they want work done by threads: give them the text from `references/rooms.md`, filled in.
