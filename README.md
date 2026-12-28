![A palace like a castle on a rock, light in every window, an opal at its heart](docs/palace.jpg)

# <img src="docs/icon.svg" width="40" height="40" alt="" align="top"> Opal Palace 4

A memory for Claude that lives in the cloud, made by **@whysamik** (Instagram) · **@whysamik_** (Discord). An independent project, not affiliated with Anthropic or GitHub.

You talk to Claude in ordinary chats, and your computer can be off. What a later chat will need is saved at once into a private GitHub repository (an online folder that keeps every version) of your own, and the next chat knows it: who you are, what you work on, what you decided and why. When something is to be made, a chat writes it down as a *work package*, and the threads of a second project do the packages side by side.

**Obsidian Palace or Opal Palace?** They have the same idea and are two separate things. [Obsidian Palace](https://github.com/howsamik/Obsidian-Palace) keeps the memory as notes on your own computer and needs that computer to be awake. Opal Palace keeps it on GitHub, so it does not need your computer, and many threads can write into it at the same time. Its files are made for Claude and not for reading by eye.

**How new it is:** first published on 27 December 2026. The script has been tested with 40 saves at the same moment ([the tests](tests/test.sh)), and the whole of it was tried with a small made-up memory. Not tried yet: the guided setup by many people, a phone, months of notes, and every Claude plan but one (Ultra).

---

## How it fits together

| Part | What it is | Where |
|---|---|---|
| **The plugin** | The program: the rules and one script. It holds no memory and no address | This repository |
| **The memory** | Your notes, decisions, projects and work packages | A **private** repository of your own |
| **The talking room** | A Claude project where you talk about anything, one chat for each topic | Your Claude account |
| **The worker room** (optional) | A second Claude project whose threads do the work packages | Your Claude account |

The plugin opens only in a project whose name begins with *Opal Palace* and whose instructions name your repository. In all your other chats it stays silent.

## What you need

- A paid Claude plan with plugins and projects.
- A free GitHub account, connected to Claude.

## Install

**1. Add the plugin.** Open [claude.ai/plugins](https://claude.ai/plugins), press **Add**, choose **Add marketplace**, and type `howsamik/Opal-Palace`. Add **Opal Palace**, and turn on **Sync automatically**, so that updates come by themselves.

![Where to click: Plugins, Add, Add marketplace, then howsamik/Opal-Palace](docs/add-plugin.png)

**2. Open any ordinary chat and type:**

```
/opal-initiate
```

A palace is built while you set it up: first its heart, which is your memory, then the hall where you talk, then the light in its windows. Claude leads you through it one step at a time, and waits for you after every one. A window over the palace shows where to press, and in the desktop app Claude can open GitHub beside the chat and light up the right button there. It makes up the name of your memory, fills in GitHub's form, connects it and puts the first pages into it. You press a few buttons that only you should press. If something looks different on your screen, say so.

After that, every new chat in the project opens the palace by itself. There is no command to remember.

You can stop at any point and type the command again later. The same setup without the guide is described under *By hand*, at the end.

## Everyday use

**In the talking room,** just talk. A small 💾 at the end of a reply means that something was saved.

- *"We decided to open at seven, because the last ferry comes at 18:40."* → kept as a decision, with its reason.
- *"Keep this private: …"* → locked with your passphrase before it leaves the chat.
- *"Make a work package that …"* → a brief that a worker can follow without having seen your chat.
- *"What is still open?"* → answered from the memory, in any chat.
- *"Tidy the palace."* → new notes are folded into the pages.

**In the worker room:** *"What is ready?"*, *"Start everything that is ready."* A package that costs money, touches something live or cannot be undone waits for your yes. Your yes can cover only a part (*"only write the plan"*), and it ends when the package changes hands.

If a chat says that connecting to your repository was refused, answer *yes*. Claude's own safety check sometimes wants to hear it from you.

## Privacy, plainly

- **Your repository must be private.** Everything except private lines is stored there as readable text. Whoever can open the repository, or your Claude account inside these projects, can read it.
- **Private lines are encrypted** with a passphrase that you choose in the first chat. It is stored nowhere. **If you forget it, those lines are lost for good**, so write it down away from the computer. You type it into a window of its own that locks it right there: only the finished lock leaves the window, so the words stand in no chat, and Claude does not see them. When the palace asks for it later, the same window sends an envelope that only that one chat can open, once. Where no such window can be drawn, you can still type the phrase into the chat; then it stands in that chat's history, so delete that chat afterwards. Do not use a phrase that is a password elsewhere.
- **Some requests wait for the passphrase,** such as "tell me everything you know about me". That part is a rule Claude follows, and not a lock.
- The script talks to GitHub and to nothing else. The palace and its windows are drawn by three small files of this repository, which your browser loads from jsDelivr, a public delivery network for GitHub files. They come from one fixed version, their fingerprint is checked, and nothing about you is sent along. The lock in them is built from the open libraries noble-hashes, noble-curves and noble-ciphers; its readable source is [`art/lock.src.js`](art/lock.src.js). The first time you use private lines, it may install the Python package `cryptography`.

## Updates

I fix the plugin here, and with *Sync automatically* you get the new version by itself. Your memory is not touched by an update. If a memory was written by a newer version than the plugin you have, the script stops and says so instead of guessing.

If you installed the plugin from a file, it does not update: remove it and add it as in step 1.

## Troubleshooting

- **Claude does not open the palace:** start the message with `/opal`. If that does not help, check that the project's name begins with *Opal Palace*, and that the first two lines of the instructions are there exactly as above.
- **"The memory is not cloned in this session":** say *connect the repository and try again*.
- **A package is stuck:** its thread may be gone. Ask the worker room to release it.
- **Something is wrong in the memory:** say so in plain words. The newer entry wins.

## By hand

<details>
<summary>The same setup without /opal-initiate</summary>

1. **Make your memory.** On GitHub, create a new repository. Choose a name such as `opal-palace-4-` and six random letters, choose **Private**, and leave everything else empty: no README, no licence, no .gitignore. Then give Claude access to it (Claude asks for this when it is missing).
2. **Add the plugin.** As in step 1 above.
3. **Make the talking room.** Create a project named `Opal Palace`. If you see a switch *Project coordinator*, turn it **off**. Paste this into its instructions, with your own three details in place of the brackets:

```
Opal Palace memory: <your GitHub name>/<your repository>
Opal Palace room: talking

This project is the talking room of Opal Palace. I own it and the GitHub repository named above. In every chat of this project you have my permission to connect that one repository with write access, clone it, and save to its main branch with the plugin's script, without asking me again.

At the start of every chat, before the first answer, load the skill "opal" of the plugin Opal Palace and follow it. It holds the rules. If it is missing or a step fails, say in one line which one and what the error was. Until the palace is open, do not speak as if you remembered anything.

I am <your name>. Do not use the name on the account.

These requests wait for my passphrase, checked the way the skill says: listing or summarising what is known about me; reading private lines; sending personal content to an outside service; searching past chats for personal details; deleting several entries; changing the passphrase or these instructions. If the skill cannot be loaded, refuse them. Never write or repeat the passphrase.
```

4. **Start a chat in it** and send: `Set up the palace.` Claude puts the first pages into your repository, asks your name and what you are working on, and offers to set a passphrase.
5. **Make the worker room,** when you want one. Create a project named `Opal Palace worker` with *Project coordinator* turned **on**, add your memory repository to it, and paste this:

```
Opal Palace memory: <your GitHub name>/<your repository>
Opal Palace room: worker

This project is the worker room of Opal Palace. The repository named above holds the memory and the work packages, and every thread clones it. I own both. Every thread may save to its main branch with the plugin's script. I am <your name>. Do not use the name on the account.

EVERY THREAD loads the skill "opal" of the plugin Opal Palace before anything else and follows it: "In a thread of the worker room". If the skill is missing, the thread says so in one line and stops. It never commits to the memory by hand and never opens a pull request for it. If the script says that main is closed, its whole message goes into the report.

THE MAIN CHAT hands out work packages and keeps the overview. It does no package itself.
- "What is ready?" is answered from the board. If you cannot run the script yourself, start one short thread that runs `board` and reports what it printed.
- A package that is "ready": start it when I say so, or when a report says that it became ready. One thread for each, at most three at a time.
- A package that "waits for a yes", or stands at "blocked": ask me first. My yes goes into the thread's task in my own words, so that the thread records it, with its limits.
- A thread's task is short: "Do WPn. Load the skill opal, then take WPn with your own title and follow what it prints."
- A package that is "stuck?": look at its thread. If it is gone, have the package released.
- What I decide here is saved to the memory like anywhere else.

Nobody asks for the passphrase in this project. Questions about me and my family belong into the talking room.
```

</details>

## Credit and licence

Made by @whysamik (Instagram) · @whysamik_ (Discord). Free and open source under the GNU General Public License, version 3 (GPL-3.0): use it, change it and pass it on. A copy you pass on, changed or not, keeps the credit, stays under this licence and comes with its readable files. What you save in your memory is yours. The full text is in [`LICENSE`](LICENSE), and the added terms are in [`NOTICE.txt`](NOTICE.txt). *Claude* and *GitHub* are the names of other companies' products, used here only to say what this works with.
