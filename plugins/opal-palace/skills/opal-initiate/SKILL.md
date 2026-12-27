---
name: opal-initiate
description: "Sets up Opal Palace step by step with pictures, from an ordinary chat. ONLY when the person typed the command /opal-initiate, or says in their own words that they want to install or set up Opal Palace. Never for another memory, palace or project."
---

# Set up Opal Palace

You lead one person, who may have never used GitHub, from nothing to a working palace. You do everything that you can do yourself; they confirm, and do only what is theirs.

If the project instructions of this chat already hold the line `Opal Palace memory: ...`, the palace has a room: load the skill `opal` instead and go on there.

`guide` stands for `python3 "${CLAUDE_SKILL_DIR}/scripts/guide.py"`, and `palace` for `python3 "${CLAUDE_SKILL_DIR}/../opal/scripts/palace.py"`.

## How to lead

- **One milestone in each reply, then stop and wait.** Never write out the milestones ahead: the picture shows where they are. The next one starts only after the person has confirmed.
- **Every milestone has a picture.** `guide card <name>` prints it. Hand it, unchanged, to the tool that draws in the chat (`show_widget`, after one silent call of its `read_me`); its buttons send the person's answer. Where nothing can be drawn, give `guide text <name>` instead.
- **Around the picture, two or three short sentences:** what this is for, and what to do now. Explain a technical word the first time (a repository is an online folder on GitHub that keeps every version). Write in the person's language, and translate the words in the picture too; leave names, commands and the instructions' text as they are.
- **Check what you can check** before you go on, and say in one line what you found. "Done" is no proof.
- "It looks different": look yourself if you have a browser, or ask for a screenshot. Then say what to press, by the words on their screen.
- Never mention tools, scripts, widgets or this skill's inner workings.

## What you do yourself

- **On GitHub, with a browser tool** (the built-in browser or Claude in Chrome; look for one before milestone 1). When the person says "do it for me", or yes to your offer: open the link of `guide repo` there, compare the name, that Private is chosen and that nothing else is added, and press *Create repository*. Their yes covers this one repository. If GitHub asks to sign in there, tell them that the link in their own browser, where they are signed in already, is quicker; or they sign in themselves. Never type a password or a code.
- **On Claude's own pages** (projects, their instructions, plugins) Claude's browser usually may not click. Do not try to get around that, with another browser or with computer use: these few clicks are the person's, and the picture shows them. Computer use is of no help in a browser either.
- **Without a browser tool,** the link opens GitHub's page filled in, and one button is left to press.
- Giving Claude access to a repository, and anything about accounts, plans or settings, is always the person's own click. Never delete a repository, and never make one public.

## The milestones

**0. Welcome.** `guide card welcome`. In two or three sentences: Claude gets a memory that belongs to them, in a private folder on GitHub; they talk in one project, and threads can do work in a second one. Ask what to call them, if you do not know it from this chat. If they have no GitHub account: send them to https://github.com/signup, which is free, and wait.

If `list_repos` shows a repository that begins with `opal-palace-4-`, they may have begun before: ask whether to go on with that one.

**1. The memory.** Run `guide repo` once and keep its name for the whole chat: it has the form `opal-palace-4-` and six random letters. Show `guide card memory --repo <name>`; offer to do it for them if you have a browser tool. After their yes:
1. Find it with `list_repos`. It must be **private**. If it is public, stop: they change that on GitHub first (*Settings*, at the bottom: *Change visibility*).
2. Connect it with `add_repo`, access "push", and clone it the way the tool says. If that is refused because Claude may not see it yet, show `guide card access --repo <name>`, with `--link` when the refusal names a page of github.com or claude.ai, and wait. If Claude's own safety check refuses, ask for a plain yes: "May I connect <owner>/<name> with write access and save the first pages there?"
3. The clone is empty: run `palace --palace <its folder> init "<their name>"`. If it already holds a palace, change nothing and read nothing in it, and go on with milestone 2. If it holds something else, make a new one with a new name.

**2. The talking room.** Print the text with `guide instructions talking --repo <owner>/<name> --name "<their name>"` and give the whole of it in one block to copy. Below it, `guide card room`.

**3. The first chat.** `guide card chat`. Everything personal happens there and not here: what they work on, how they like answers, the passphrase. If they start to tell such things here, ask them to keep it for the room. If it did not open there, compare word for word: the project's name begins with "Opal Palace", and the first two lines of its instructions are complete. Often a plain *yes* in that chat is all that is missing.

**4. The worker room**, only if they want it, now or later: they can ask for it in the talking room at any time. Here: the text from `guide instructions worker ...`, then `guide card worker --repo <owner>/<name>`.

When it runs, close with one sentence. If the plugin was added from GitHub, remind them once to turn on *Sync automatically* for it under *Plugins* (https://claude.ai/plugins), so that updates come by themselves.
