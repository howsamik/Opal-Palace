#!/bin/bash
# The tests of Opal Palace. They run on a local stand-in for GitHub, need no network and touch nothing outside a temporary folder.
#   bash tests/test.sh            from the repository's root; about a minute
# Read the numbered parts by eye; the lines "ok" and "FAIL" judge themselves, and the last line counts them.
# Run it where no real memory is cloned: part 12 looks for memories nearby. The people and places in it are made up.
PLUGIN="$(cd "$(dirname "$0")/../plugins/opal-palace/skills/opal" && pwd)"; LOG=$(mktemp)
{
set -u; T=$(mktemp -d); export TMPDIR=$T; HUB=$T/hub.git; git init -q --bare -b main $HUB
mkdir -p $T/seed && cp -r "$PLUGIN/assets/memory/." $T/seed/
mkdir -p $T/seed/core; cat > $T/seed/core/identity.md <<'SEED'
# Who Robin is

Robin Vale is a made-up person for this trial: 29, runs a small night cafe in a harbour town and walks long trails on days off.

- Works Wednesday to Sunday; Monday and Tuesday are free.
- Not a programmer.
SEED
mkdir -p $T/seed/core; cat > $T/seed/core/preferences.md <<'SEED'
# Preferences

How Robin wants every reply shaped.

- Short answers, in plain words. Explain a technical word the first time.
- Say plainly what was not checked.
- When there is a choice, recommend one.
SEED
mkdir -p $T/seed/projects/lantern-cafe; cat > $T/seed/projects/lantern-cafe/now.md <<'SEED'
# Lantern Cafe

What: a one-page website for Robin's night cafe, with the menu and the opening hours

## Status

Nothing is built yet. The name and the colours are settled: dark blue with warm yellow.

## Open work

1. The menu page.
2. The opening hours.

## Working rules

- Plain HTML in one file, no libraries.
- Prices are in euros and end in .50 or .00.
SEED
mkdir -p $T/seed/projects/trail-log; cat > $T/seed/projects/trail-log/now.md <<'SEED'
# Trail Log

What: a small Python script that adds up the kilometres Robin walks

## Status

Nothing is built yet.

## Open work

1. The format of the log file.
2. The script that reads it.

## Working rules

- Python's own library only.
- Distances in kilometres with one decimal.
SEED
cd $T/seed; git init -q -b main; git add -A; git -c user.name=t -c user.email=t@e.x commit -qm seed; git remote add origin $HUB; git push -q origin main
room(){ git clone -q --depth 1 file://$HUB $T/$1 2>/dev/null; cd $T/$1; [ $# -gt 1 ] && git checkout -q -b $2; }; S=$PLUGIN/scripts/palace.py; P="python3 -B $S"
echo "== 1 a chat starts"; room chatA; $P start | wc -c; $P start lantern-cafe | sed -n '1,6p' | cut -c1-90
echo "== 2 saves, private lines"; echo "Robin's supplier for lamps is Baltic Glow." | $P save fact "Lamp supplier"; printf 'The cafe opens at 19:00.\nWhy: the harbour empties after the last ferry.\n' | $P save decision "Opens at 19:00" --in lantern-cafe; echo "no why" | $P save decision "x"; echo "secret" | $P private save
echo "a phrase of two lamps and one harbour" | $P pass set; echo "short" | $P pass set; echo "Robin's sister Ada is moving out and nobody knows yet." | $P private save; $P private read; echo "a wrong phrase of nine lamps in town" | $P pass check; echo "A Phrase of two lamps, and ONE harbour!" | $P pass check; $P private read
git -C $HUB grep -il "ada\|two lamps" main | wc -l; git -C $HUB log --format=%s main | head -5
echo "== 3 a second chat sees it"; room chatB; $P start lantern-cafe | grep -c "Baltic Glow\|Opens at 19:00"; $P find lamp | cut -c1-100
echo "== 4 packages"; echo "Make menu.html." | $P package new lantern-cafe "Menu page"; echo "Put it online." | $P package new lantern-cafe "Go live" --big; $P board
echo "== 5 the worker, on a branch with unfinished work"; room w1 claude/w1; echo wip > unfinished.txt; git add unfinished.txt; $P package take WP2 --by w1; $P package approve WP2 --by Robin; $P package take WP1 --by "menu thread" | head -4; git status --short; git branch --show-current; echo '<h1>Menu</h1>' > $T/menu.html; $P file lantern-cafe $T/menu.html; echo "Made menu.html." | $P package report WP1 done --by "menu thread"; $P board
echo "== 6 ten threads at once take the same package"; for i in $(seq 10); do room r$i claude/r$i; done; for i in $(seq 10); do (cd $T/r$i; $P package take WP2 --by "racer $i" > $T/r$i.out 2>&1) & done; wait; grep -l "is yours" $T/r*.out | wc -l; grep -h "NOT DONE" $T/r*.out | sort | uniq -c
echo "== 7 ten threads save three notes each and make a package each, at once"; t0=$(date +%s); for i in $(seq 10); do (cd $T/r$i; for k in 1 2 3; do echo "fact $i-$k" | $P save note "note $i $k" --in trail-log --by "racer $i"; done; echo "brief $i" | $P package new trail-log "Package $i") > $T/s$i.out 2>&1 & done; wait; echo "$(( $(date +%s)-t0 )) s"; grep -h "NOT DONE\|Traceback" $T/s*.out | sort | uniq -c; cd $T/chatB; $P start trail-log | grep -c "^- \[.*note .*fact"; $P board | grep -c "^  WP"; ls $(git rev-parse --git-common-dir)/palace-tree/packages | sort -V | tr '\n' ' '
echo; echo "== 8 keeper"; $P tidy begin --by keeper | head -3; (cd $T/chatA; $P tidy begin --by other); sed -i 's/Nothing is built yet\./Thirty facts are in./' $TMPDIR/opal-tidy-$(id -u)/projects/trail-log/now.md; ids=$($P start trail-log >/dev/null; ls $(git rev-parse --git-common-dir)/palace-tree/projects/trail-log/notes | sed 's/.md$//' | head -29 | tr '\n' ' '); $P tidy finish $ids; $P start trail-log | grep -c "^- \[.*note .*fact"; $P start trail-log | grep "Thirty"; ls -a | grep tidy
echo "== 9 main is closed to threads"; printf '#!/bin/sh\nwhile read o n r; do [ "$r" = refs/heads/main ] && [ -f %s/closed ] && { echo "protected branch" >&2; exit 1; }; done; exit 0\n' $T > $HUB/hooks/pre-receive; chmod +x $HUB/hooks/pre-receive; touch $T/closed; cd $T/r1; echo "left on a branch" | $P save note "closed main" --in trail-log --by "racer 1"; git -C $HUB branch | grep -c palace; rm $T/closed; cd $T/chatA; $P start trail-log | grep -c "left on a branch"; $P tidy begin --by k2 >/dev/null; $P tidy finish $(ls $(git rev-parse --git-common-dir)/palace-tree/projects/trail-log/notes | sed "s/.md$//" | tr "\n" " "); echo "after tidying, back again: $($P start trail-log | grep -c "left on a branch")"
echo "== 10 errors"; $P start nowhere; $P package take WP99 --by x; $P read nothing; $P nonsense | head -1; $P project new "Lantern Cafe" "again"; $P start --package WP1 | head -3

ok(){ if grep -q -- "$2" <<<"$1"; then echo "  ok   $3"; else echo "  FAIL $3 :: $(head -c 300 <<<"$1")"; fi; }
no(){ if grep -q -- "$2" <<<"$1"; then echo "  FAIL $3"; else echo "  ok   $3"; fi; }
echo "== 11 a yes has limits, and a report can be renewed"; cd $T/chatA; echo "Put it online." | $P package new trail-log "Go live two" --big >/dev/null; N=$($P board | grep "Go live two" | grep -o "WP[0-9]*")
ok "$($P package take $N --by a)" "waits for a yes" "no start without a yes"
ok "$($P package approve $N --by Robin --only "write the plan, buy nothing")" "covers only" "a limited yes is recorded"
ok "$($P board | grep $N)" "covers only: write the plan" "the board shows the limit"
X=$($P package take $N --by "plan thread"); ok "$X" "THE YES COVERS ONLY: write the plan" "the worker is told the limit"
ok "$(echo all | $P package report $N done --by "plan thread")" "covers only" "it cannot be reported as done"
ok "$(echo "first text: recommends the eu name" | $P package report $N blocked --by "plan thread")" "is blocked" "reported as blocked"
ok "$(echo "second text: the com name was chosen" | $P package report $N blocked --by "plan thread")" "is blocked" "the same thread renews its report"
X=$($P read $N); ok "$X" "second text" "the new report is there"; no "$X" "first text" "the old one is gone"
ok "$(echo x | $P package report $N blocked --by "somebody else")" "NOT DONE" "another thread cannot overwrite it"
ok "$($P package take $N --by b)" "NOT DONE" "a blocked package cannot simply be taken"
ok "$($P package release $N)" "new yes" "release asks for a new yes"; ok "$($P board | grep $N)" "waits for a yes" "the board says so"; no "$($P board | grep $N)" "covers only" "the old limit is gone"
$P package approve $N --by Robin >/dev/null; X=$($P package take $N --by "second worker"); ok "$X" "An earlier report" "the next worker sees the earlier report"; no "$X" "COVERS ONLY" "a full yes has no limit"
echo "stuck, needs a price" | $P package report $N blocked --by "second worker" >/dev/null; ok "$($P package approve $N --by Robin --only "buy the com name")" "may start" "the next yes works straight from blocked"; ok "$($P package take $N --by "third")" "needs a price" "and keeps both reports"; ok "$($P read $N | grep -c "^--- earlier")" "2" "two earlier reports kept"
ok "$($P package release WP999)" "there is no WP999" "release of nothing is refused"; ok "$($P read WP999)" "there is no WP999" "so is reading it"
S1=$($P board | grep "\[ready\]" | head -1 | grep -o "WP[0-9]*"); $P package take $S1 --by gone >/dev/null; ok "$($P package release $S1)" "is free again" "a small one is simply free again"; ok "$($P board | grep "$S1 ")" "\[ready\]" "and ready"
echo "== 12 the program finds the memory by itself"; mkdir -p $T/alone/work; git clone -q file://$HUB $T/alone/memory; cd $T/alone/work; H="env HOME=$T/alone"; ok "$($H $P board)" "Work packages" "from another folder"; cd /; ok "$($H $P board 2>&1)" "Work packages\|more than one\|not cloned" "from the root folder: answers, never guesses"
git clone -q file://$HUB $T/alone/memory2; cd $T/alone/work; ok "$($H $P board)" "more than one memory" "two memories: it asks which"; ok "$($H $P --palace $T/alone/memory board)" "Work packages" "--palace names one"
mkdir -p $T/empty/x; cd $T/empty/x; ok "$(env HOME=$T/empty $P start)" "not cloned" "no memory here: it says so"; git init -q $T/empty/other; ok "$(env HOME=$T/empty $P --palace $T/empty/other start)" "not the clone of a memory" "another repository is refused"
cd $T/alone/memory; echo '{"format": 2}' > opal.json; git -c user.name=t -c user.email=t@e.x commit -qam newer; git push -q origin HEAD:main; cd $T/chatA; ok "$($P start)" "Update the plugin" "a newer memory is not touched"; ok "$(echo x | $P save note "x")" "Update the plugin" "nor written"
echo "== 13 a new palace"; git init -q --bare -b main $T/new.git; git clone -q $T/new.git $T/newhome 2>/dev/null; cd $T/newhome
ok "$($P init)" "missing in the command" "init wants the person's name"; ok "$($P init "Mira")" "for Mira" "init in an empty repository"; X=$($P start); ok "$X" "called Mira" "it opens and knows the name"; ok "$X" "Setup: not finished" "it knows that setup goes on"; ok "$($P init "Eve")" "not empty" "init never overwrites"
$P project new "Garden" "a vegetable garden" >/dev/null; ok "$($P start garden)" "a vegetable garden" "first project"; ok "$($P setup done)" "finished" "setup is finished"; X=$($P start); ok "$X" "Set up on 20" "it says since when"; no "$X" "not finished" "and stops asking"; ok "$($P setup done)" "NOT DONE" "only once"; ok "$X" "No passphrase is set" "it says that the passphrase is missing"
echo "== 14 the guide"; G="python3 -B $PLUGIN/../opal-initiate/scripts/guide.py"
ok "$($G repo)" "name: opal-palace-4-[a-z0-9]\{6\}$" "a name with six random letters"; no "$($G repo | head -1)" "$($G repo | head -1)" "a new one each time"; ok "$($G repo)" "github.com/new?name=opal-palace-4-[a-z0-9]*&visibility=private" "the link asks for a private one"
for c in welcome memory access room chat hall passphrase ready worker done; do $G card $c --repo mira/opal-palace-4-k7m2qx --name Mira | python3 -c "
import sys,html.parser
class H(html.parser.HTMLParser):
    n=[]; bad=0; main=0; ids=[]
    def handle_starttag(s,t,a):
        a=dict(a); s.main+=a.get('class')=='m'; s.ids+=[a['id']] if 'id' in a else []; t in ('br','link','input') or s.n.append(t)
    def handle_endtag(s,t): s.bad+= not s.n or s.n.pop()!=t
h=H(); x=sys.stdin.read(); h.feed(x)
print('  ok   card $c' if not h.n and not h.bad and len(x)<3000 and x.count('integrity=')==2 and h.ids.count('opal')==1 and h.ids.count('win')==1 and h.main==('$c' not in ('done','passphrase')) else '  FAIL card $c')"; ok "$($G text $c --repo mira/opal-palace-4-k7m2qx)" "The heart" "text $c"; done
A="$PLUGIN/../../../../art"; for f in css js; do ok "$($G card done)" "opal.$f\" integrity=\"sha384-$(openssl dgst -sha384 -binary $A/opal.$f | base64 -w0)\"" "the fingerprint of opal.$f fits the file"; done; ok "$($G card ready --name "O'Neil <b>")" "Welcome home, O&#x27;Neil &lt;b&gt;" "a name cannot break a card"
ok "$($G card memory --repo 'x\"><script>')" "NOT DONE" "no strange repository name"; ok "$($G card access --repo a/b --link https://example.org)" "NOT DONE" "no link to another site"; ok "$($G card access --repo a/b --link https://github.com/settings/installations)" "settings/installations" "a link to GitHub is shown"
X=$($G instructions talking --repo mira/opal-palace-4-k7m2qx --name "Mira"); ok "$(head -2 <<<"$X" | tr '\n' ' ')" "^Opal Palace memory: mira/opal-palace-4-k7m2qx Opal Palace room: talking" "the talking room's text starts right"; ok "$X" "I am Mira\." "with the name"; no "$X" "<your" "and no gaps"; X=$($G instructions worker --repo mira/x --name "Mira"); ok "$X" "room: worker" "the worker room's text"; no "$X" "<your" "without gaps too"
ok "$($G text chat)" "Send: Set up the palace" "the first message needs no command"; ok "$($G card memory --repo mira/x --browser)" "Show me on the page" "with a browser it offers to show the real page"; no "$($G card memory --repo mira/x)" "Show me on the page" "without one it does not"; ok "$($G card passphrase --lang sk)" 'data-lang="sk"' "the window's language"; ok "$($G ring 'Say "yes"' --say "Hier")" '("Say \\"yes\\"","Hier")$' "the ring takes any words"
echo "== 15 the passphrase in its window"; ok "$(cat $A/opal.js)" "LOCK=\"sha384-$(openssl dgst -sha384 -binary $A/lock.js | base64 -w0)\"" "the fingerprint of lock.js fits the file"
if command -v node >/dev/null; then cd $T/newhome; js(){ node -e 'require(process.argv[1]);const L=globalThis.opalLock,[,,f,...a]=process.argv;Promise.resolve(L[f](...a)).then(x=>console.log(x))' $A/lock.js "$@"; }; W="Two Lámps, one harbour; three boats!"
ok "$(js count "$W")" "^28$" "it counts letters and digits only"; X=$(js make "$W"); ok "$(echo "Set the lock: ${X%??}xx" | $P pass lock)" "copied with a mistake" "a slip in copying is caught"; ok "$(echo "a.b.c" | $P pass lock)" "NOT DONE" "nonsense is refused"; ok "$(echo "Set the lock: $X" | $P pass lock)" "passphrase is set" "the window's lock is accepted"; ok "$(echo "$X" | $P pass lock)" "set already" "and never replaced"
echo "Mira is planning a move." | $P private save >/dev/null; ok "$($P private read)" "the lock is closed" "private lines stay shut"; Q=$($G card open | grep -o 'data-line="[^"]*"' | cut -d'"' -f2); ok "$(js ask "$Q")" true "the window understands the question"; ok "$(js open "two lamps, one harbour; four boats" "$Q")" "^null$" "other words open nothing"
Y=$(js open "two lamps one harbour three boats" "$Q"); no "$Y" "lamps" "the answer does not hold the words"; ok "$(echo "Open the palace: $Y" | $P pass open)" "PASS" "the right words open it"; ok "$($P private read)" "planning a move" "and private lines can be read"; ok "$(echo "$Y" | $P pass open)" "not waiting" "the same answer works once"; $P pass ask >/dev/null; ok "$(echo "$Y" | $P pass open)" "^FAIL" "an old answer opens nothing later"; ok "$(echo "TWO lamps, one harbour: three boats" | $P pass check)" "PASS" "typed into the chat it works too"
else echo "  (no node here: the window's own part is not tested)"; fi
} 2>&1 | tee $LOG
echo; echo "ok: $(grep -c '^  ok ' $LOG)   FAIL: $(grep -c '^  FAIL ' $LOG)"; ! grep -q '^  FAIL ' $LOG
