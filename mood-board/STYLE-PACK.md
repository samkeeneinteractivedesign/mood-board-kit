# Style pack recipe

How to turn a style group into a style pack: a folder a fresh chat can design from without guessing.

**The owner** is the person whose board it is. Their own rules are in `settings.md`. Read that first: its rules apply to every step here. Words are defined in `../GLOSSARY.md`.

To start it, the owner says something like: "Follow `mood-board/STYLE-PACK.md` for the group NAME."

## The ten steps

| Step | Who | In | Out |
|---|---|---|---|
| 1. Pick | Owner | The board | `groups/NAME.json` |
| **Read** | Main chat, with the `read-images` skill | Each picked image | `readings/`, and a summary of the group. Shown on the board |
| 2. Say why | Owner, asked by the main chat | The group | The owner's words, in the same file |
| 3. Check the edges | Main chat suggests, owner decides | The group and the board | Final group, 2 or 3 "close, but not it" |
| 4. Copy the pictures | Main chat | The final group | `styles/NAME/refs/` |
| 5. Study | Main chat | `refs/` | `evidence.json`, `crops/`, `findings.json` |
| **6. First stop** | **Owner** | `review.html` | What is right, wrong or missing |
| 7. Write the pack | Main chat | All of the above | `facts.json`, `source/`, and the other files listed in step 7 |
| 8. Blind rebuild | A fresh chat rebuilds, the main chat fixes the notes | The notes alone | `tests/` |
| **9. Second stop** | **Owner** | A few designs by a fresh chat | One picked, with the reason |
| 10. Finished | Main chat checks | | The pack, or another try |

The owner may leave between any two steps. After each step, set `step` in the group file to the number just finished. To pick up again, read that number.

## Before you start

From `mood-board/`, with the group's name for NAME:

```bash
swiftc -O tools/pixels.swift -o /tmp/pixels
mkdir -p groups readings measured ../styles/NAME/{refs,crops,source,tests}
```

The first line builds the measuring tool. Run it again if `/tmp/pixels` has gone.

The owner asking for this recipe is their yes to writing in `styles/NAME/`, `mood-board/groups/`, `mood-board/readings/`, and `mood-board/measured/`, and nowhere else. Anything more, such as a project's folder in step 9, needs its own yes.

## Rules

- **The images are the truth.** Notes hold what images can't show or a chat reads badly. Before you say how something looks, open the image.
- **The owner's words win.** Copy them exactly, typos included. Never tidy them, and never write a guess as if they had said it. If they gave no reason, write "no reason given".
- **Four kinds of note, never mixed:** measured by a tool, seen (and pointing to a spot), guessed, and the owner's words.
- **Nothing about a project goes in the pack.** Which family leads, what a screen does and how its controls work belong to the project.
- **Leave the board alone.** Images and tags don't change.
- **Fresh means fresh.** Steps 8 and 9 need an agent that has seen none of this. Get the owner's yes before starting any agent. Step 6 asks for steps 8 and 9 together, with the number of agents. More than that number needs a new yes.

## Step 1. Pick

The owner opens the board with `open-board.command`, presses **Pick a style group**, names the group and picks images by eye. **Make no suggestions yet.** To use a picture that isn't on the board, put it in `images/` and press **Scan new**.

The board saves `mood-board/groups/NAME.json`. `NAME` is the group's first name in lower case with dashes. It stays the same if the owner renames the group later. It looks like this:

```json
{
  "name": "The owner's name for it",
  "step": 1,
  "picked": [
    { "image": "assets/ID.jpg", "source": null }
  ],
  "why": { "drew_you_in": "", "must_survive": "", "by_accident": "" },
  "turned_down": []
}
```

`image` is a path from `mood-board/`. `source` is a link to where it came from, or `null`. If the owner has since taken an image off the board, it is in `removed/assets/`.

`step` is 0 while the owner is still picking, 1 when they press Done picking, and 2 when they have been through the three questions. You set it from 3 on.

The board adds more fields as they are needed. `table` is where the images sit on the owner's table: **ignore it**, it is only for them to think with. **Change only the fields a step tells you to,** and leave the rest as they are. The owner may have the board open: it picks up your changes when they come back to it, so don't write to the file while they are answering.

## Read the images

Do this as soon as `step` is 1 or more, and again whenever an image is added. It has no number because it can come back at any time. `python3 tools/board.py unread NAME` lists the picked images with no reading yet.

1. Follow the `read-images` skill, `../.claude/skills/read-images/SKILL.md`, for each image listed. Read the picture in `assets/`. Below, `.jpg` stands for whatever its real ending is. Measure it with `/tmp/pixels measure assets/ID.jpg --out measured`, which writes `measured/ID.json`; [Tools](#tools) says how to build it. Save the reading as `readings/ID.json`, where `ID` is the image's file name without its ending. Its `image` is `../assets/ID.jpg` and its `measured` is `"../measured/ID.json"`. One image has one reading, whichever groups it is in, so use one that is already there.
2. Run the skill's check from the repo root on the new readings.
3. Write the group's summary into the group file, and leave `owner` alone: `"summary": { "ai": "", "owner": "" }`. This takes the place of the skill's `group.json`. Write a new `ai` when images are added or taken out.

The step is done when `unread` prints nothing and the group has a summary. Tell the owner it is ready: **Readings** in the tray shows the summaries, which they can edit, and everything behind them. Clicking an image in the tray goes straight to its notes. They don't have to answer or edit anything.

The owner's words in `why`, `described` or a summary may come after they read yours. When it matters what they thought unprompted, ask.

## Step 2. Say why

The board asks these three after Done picking. If any answer in `why` is empty, ask once in the chat whether they meant to leave it. Ask nothing else. The readings don't wait for these answers, and these answers don't wait for the readings.

1. What drew you in?
2. What must survive?
3. What is there by accident?

Save the answers word for word in `why`. "I don't know" is an answer.

The board can't read video, but stills from one work. Name them `clip-f1.jpg`, `clip-f2.jpg` and so on before scanning, and they count as one video. If such frames were picked, the board then offers two **optional** boxes for each video, Video and Audio. They are saved in `described`, under the frames' file name without `-f4.jpg`:

```json
"described": { "clip": { "video": "", "audio": "" } }
```

**Never chase an empty one.**

## Step 3. Check the edges

Every picked image has a reading by now. Open the images again, all of them, and compare. Everything on the board is listed in `board.json`, with its tags if it has any. Use it to find others that might belong, and open those too. Skip anything in `removed/`.

Choose up to five picked images that seem not to fit, and up to five others that might. Add them to the group file, each with one line saying why:

```json
"suggested": [
  { "image": "assets/...", "kind": "add", "why": "Same grain, and the subject is cut off the same way" },
  { "image": "assets/...", "kind": "remove", "why": "The only one with a clean edge" }
]
```

`kind` is `add` or `remove`. Tell the owner they are ready: on the board, **Suggestions** in the tray shows them one at a time. The board then updates `picked` and `turned_down` itself, and marks each in `answered`. The step is done when every suggestion is in `answered`.

Every image that ends up outside the group is in `turned_down`, with the owner's reason in their words. An empty reason means "no reason given":

```json
{ "image": "assets/...", "source": null, "reason": "too tidy" }
```

Choose the two or three closest as "close, but not it". They show where the style ends. If there are none, carry on and say so in `gaps.md`.

## Step 4. Copy the pictures

Copy the picked images and the "close, but not it" ones from `assets/` to `../styles/NAME/refs/`, under the same names. They are the owner's own files at full size, so nothing needs capturing again. If the owner has a sharper version of one, use that and keep the name.

If one is so small that text or detail can't be read, say so in `gaps.md`.

## Step 5. Study

This is the step that matters most. Work through the images **one at a time, at full size**. No contact sheets. Finish and save one record before you open the next image.

For each image:

Start from its reading in `readings/`. Look at the picture again, check each `seen` note against it, correct it, and add what you missed. If you swapped in a sharper copy, the boxes change too. The reading itself stays as it is.

1. **Measure:** `/tmp/pixels measure ../styles/NAME/refs/* --out ../styles/NAME/measured`. It writes `measured/ID.json` for each image. Put that path in the record, `"measured": "measured/ID.json"`, and don't copy the numbers. `accents` includes small colours, with boxes in `at` that say where they are. It still leaves out faint marks, such as pale small text or lines a pixel or two wide, so look for those yourself.
2. **Look** at the whole image.
3. **Crop** the parts that carry the look, enlarged 3 or 4 times, and look at those: `/tmp/pixels crop IN OUT x0 y0 x1 y1 4`. Save the good ones in `crops/`.
4. **Write** all seven headings below. Every one gets an answer, even if it is "none here".

| Heading | Say |
|---|---|
| `colour` | How much of each, and its job. What the small ones are for |
| `layout` | Where things sit, how big they are, what is empty |
| `line` | Weight, ends, smooth or stepped, how dense |
| `type` | Kind of face, size, spacing between letters and between lines, alignment |
| `texture` | Grain, dither, pattern, blur, and their scale in pixels |
| `layers` | What covers what, and what happens where things overlap |
| `oddities` | What a tidy designer would clean up |

**How exact:** `main` images get exact positions and sizes, in pixels. The rest get the habit, such as "text sits off centre and most of the picture is empty". Choose one to three main images per family, the clearest ones. Usually you only know which after a first pass, so go back and add the positions.

**What words can't carry,** such as a plant, a face or a tangled mesh: name it, point to a close-up, and say how it is drawn, not what shape it is.

**Video frames:** study a frame like any image. If several frames of one video were picked, also say what changes between them and what stays still. Leave timing out. If the owner described the video (`described` in the group file), copy their words into `frames.said` on the record of every frame picked from it. "Fast" or "snaps" there is their word, not a measurement.

**Sound:** only what the owner says. It is always marked as not heard. Their words are in `described`: copy them into `sound.said`, with `by` set to `owner`.

**Leave out** anything that belongs to the app the picture came from, such as a mute button or a GIF badge. Mention it once so nobody draws it.

### Words that have caused mistakes

- "Translucent" in one place and "solid" in another. Choose one, everywhere.
- "Rare" against "one in five". Use counts.
- "22 tiles", then a list of 24. Count again, and check that rows and heights add up.
- "On the right". Give the pixels.
- "Speckled" or "grainy". Say how big, how many, and whether you can see it at normal size. Rebuilds draw it far too strong.
- A measured colour with no job. Say what it is on, or say you don't know.

### `evidence.json`

A list with one record per image:

```json
[{
  "id": "ID",
  "image": "refs/ID.jpg",
  "source": null,
  "family": "short-name",
  "role": "main",
  "subject": "One plain line",
  "measured": "measured/ID.json",
  "seen": {
    "colour":   [{ "note": "Orange marks one fault, two 15 px squares", "at": [[104, 697, 120, 713]] }],
    "layout":   [{ "note": "...", "at": [[0, 0, 600, 400]], "crop": "crops/FILE.png" }],
    "line":     [{ "note": "none here" }],
    "type":     [{ "note": "..." }],
    "texture":  [{ "note": "..." }],
    "layers":   [{ "note": "..." }],
    "oddities": [{ "note": "..." }]
  },
  "guessed": ["What it might mean, or how it might move"],
  "owner": ["Their words about this image, exactly"],
  "frames": { "changes": "", "stays": "", "said": "", "timing": "not measured" },
  "sound": { "said": "", "by": "owner", "heard": false }
}]
```

- `id` is the file name without its ending, wherever the image came from.
- `owner` and `guessed` are always lists, even with one line in them.
- `role` is `main`, `support` or `not-it`. A `not-it` record needs only `id`, `image`, `role` and the owner's reason in `owner`, or "no reason given".
- `at` is a list of boxes, each `[left, top, right, bottom]` in pixels of the file in `refs/`. Leave it out only for the whole picture or "none here".
- `frames` and `sound` appear only when there is something to say.

The first look, the fifteen questions and the summaries stay in `readings/`. Don't retype them here: `pack.py` copies them into the pack's own `readings/`, with the owner's edits, each time it runs.

### `findings.json`

What the owner checks first. Keep it to **three to seven findings**: the few things that seem to make the style. Always list at least one family. If the images hold several distinct looks, each is a family of its own.

```json
{
  "families": [{ "id": "short-name", "name": "Plain name", "what": "One line" }],
  "findings": [{ "text": "Labels print over everything and nothing moves aside", "images": ["ID"], "verdict": "", "owner": "" }]
}
```

Leave `verdict` and `owner` empty until the first stop. Then, from `mood-board/`:

```bash
python3 tools/pack.py check ../styles/NAME
python3 tools/pack.py page ../styles/NAME
```

Fix whatever `check` lists. `page` writes `review.html`.

## Step 6. First stop

Open `review.html` for the owner. The board links to it too: **Did I see this right?** in the group's tray. It shows the group's summary, the families, the main images large, and the numbered findings, then the full notes for every image, its reading included. Ask:

1. For each finding, one by one: right, wrong, or missing something?
2. Is anything important not here?
3. Are these the right main images?
4. Only if there are several families: one pack holding all of them, or separate packs? **If unsure, one pack.**
5. May I start fresh agents: two for the blind rebuild, one more if it fails, and one for the designs?

"Looks good" is not an answer to question 1. Ask again about any finding they didn't mention.

Write no rules before they answer. Then:

- Set each finding's `verdict` to `right`, `wrong` or `missing`, with their exact words in `owner`. Once a wrong or missing one is corrected, show them the new wording and set it to `right` only if they agree.
- Save their words in `owner` in `evidence.json` when they are about one image. Start `intent.md` with the ones about the style.
- Run `check` and `page` again.
- For separate packs, make a group file and a folder for each, and move each image's record, picture and close-ups to its own. Every new group file starts at `step` 6. Carry on with one.

## Step 7. Write the pack

In `styles/NAME/`:

| File | Holds |
|---|---|
| `START.md` | The way in. **Open the main images first**, then the group's summary, `group.json` in `readings/`: `owner` if there is one, or else `ai`, called the AI's. Then what to read and in what order, the families, and a short "never" list. Ends with the date and the images it was made from |
| `facts.json` | Every exact value `RULES.md` and `DESIGN.md` need, once each, with where it came from. See "Facts" below |
| `source/`, holding its own `RULES.md` and `DESIGN.md` | The two documents as you write them, with placeholders such as `{{warning-orange}}` for exact values |
| `RULES.md` | **Built, never typed.** How to draw it, first what all families share, then each family. **Every rule names the images it came from.** Ends with a few checks a designer can run on their own work |
| `DESIGN.md` | **Built, never typed.** Exact values for ordinary interface parts: colours, type, spacing. How controls look goes here, marked as a guess when no image shows one |
| `intent.md` | Only the owner's words, with what each was said about: the three answers from step 2, the first stop, later the second stop |
| `motion.json` | What moves, as far as it is known. See "Motion" below |
| `gaps.md` | What is unknown, untested or known to be wrong |
| `specimens/` | Working pieces of code, each with its picture. Empty until a project needs one |
| `readings/` | Copied by `pack.py`: the first look, the questions and the summary for each image, and `group.json` for the group. **Answers marked guessed are guesses**, not rules |
| `evidence.json`, `measured/`, `findings.json`, `refs/`, `crops/`, `review.html` | From steps 4 to 6 |

When writing rules:

- Say how to draw it, not how it feels. "Lines are 1 to 3 px, pale, no taper", not "delicate".
- Take rules only from `main` and `support` images. Use the `not-it` ones to say where the style stops.
- Every finding the owner called right needs a rule. So does everything they said must survive. Nothing they called an accident gets one.
- Say what a reference's pixels become on a small screen. In one test, sizes taken straight from an image were too small to read on a phone.
- Read both documents against `evidence.json`. In one test they disagreed on counts and exceptions, and the rebuilds went wrong there.

### Facts

Never type a measured value. Name it in `facts.json`, and write its name in the document: `Faults are {{warning-orange}}, about {{fault-size}} each`.

```json
{
  "warning-orange": { "from": "ID:measured.accents.0.hex" },
  "fault-size": { "value": "15 px", "images": ["ID"], "by": "seen" },
  "body-text": { "value": "17 px", "by": "owner" }
}
```

- `from` points to a value a tool measured: the record's `id`, a colon, then the way to it. Lists count from 0. The script looks the value up.
- `value` is for anything read by eye or decided. `by` is `seen`, `guessed` or `owner`, and `images` names the records it came from. Only the owner's may have none.

Then run `python3 tools/pack.py build ../styles/NAME`, and `check`. `build` stops if a fact is broken. Otherwise it prints every line that changed. **Read those lines:** if you measured an image again, the same place in a list may now hold another colour.

`check` can't tell whether a pointer leads to the *right* value, whether a value read by eye is true, or whether a number, a colour's name or `rgb()` in a sentence should have been a fact.

### Motion

Still being worked out. For now `motion.json` holds `"status": "not measured"`, what was seen to change between frames, and guesses marked as guesses. **No timings, speeds or easing.**

## Step 8. Blind rebuild

Shows what the notes are missing. Runs without the owner.

1. **Choose three main images,** plus a spare for a retry. If there are too few, take supporting images and give their notes exact positions first. Two are for learning. The third is the **fair one**: don't correct its notes between rounds, so it shows whether the method works and not only the corrections.
2. **Make an empty folder outside the repo.** When `check` says ok, copy in only the built `RULES.md` and `DESIGN.md`, `evidence.json`, the `measured/` folder it points to, and `tools/render.sh`. No images and no crops. Agents may share one temporary folder with this chat, so move any close-ups out of it first. In the copy, take the "close, but not it" records and every `source` link out of `evidence.json`, and the files of those records out of `measured/`.
3. **Round 1:** a fresh agent rebuilds the two learning images, with the brief below.
4. **Check the agent's log.** It is the `.output` file named when the agent started. It is large, so search it for `refs/`, `assets/` and `crops/` and don't open it whole. If the agent opened an original, throw the round away. If you can't check, say so in `RESULTS.md`.
5. **Compare** each rebuild with its original, by eye and at full size, then with `/tmp/pixels compare REF REBUILD`. The scores mean closeness, not quality, and `detail` only counts edges. Trust your eyes first.
6. **Sort every difference,** and everything the agent says it guessed:
   - *The notes didn't say, or disagreed.* Fix the notes. If it would happen in other images too, fix the rule, in `source/` or `facts.json`, and build again.
   - *Words can't carry it.* Point to a close-up. It doesn't count as a failure.
   - *It doesn't matter.* Leave it.
7. **Round 2:** another fresh agent, the corrected notes, all three images.
8. **Passed** when the fair one shows every finding marked right **that names that image**, and whatever must survive that can be seen in it. If not, fix the notes, use the spare as the new fair one, and run one more round. If it still fails, stop: write what fails in `gaps.md`, show the owner the pictures, and let them choose between more work and going on.

Some of what must survive is a feeling, such as warmth. You can't judge that. Say so, and show the owner the pair at the second stop.

Save the pictures in `tests/round1/` and so on, and the scores, what was guessed and what was fixed in `tests/RESULTS.md`.

### Brief for the rebuild

This wording has been tested. Fill in the capitals and change nothing else, so results can be compared.

```text
You are the subject of a blind reconstruction test. You will rebuild NUMBER pictures you have never seen, using only written notes.

Work only inside this folder: FOLDER
STRICT: read nothing outside that folder. Do not open, search or list any other folder, do not look for the original images, do not use the web, and do not start other agents. The test is worthless if you see the originals. If you see one by accident, say so.

The folder holds the notes (every file there except render.sh). Read all of them in full first.

Recreate these pictures as closely as the notes allow, with content in the right positions and at the right sizes:
- ID at WIDTH x HEIGHT px

For each, write one self-contained HTML file (canvas, SVG or CSS, inline JS, no network, no external files, fixed random seed), named ID.html. The page must fill exactly WIDTH x HEIGHT, with no margin. Render it:
./render.sh $PWD/ID.html $PWD/ID.png WIDTH HEIGHT
Look at each PNG you rendered with the Read tool, compare it with the notes, and improve it. Do at most three render rounds per picture. Where the notes are silent, make your best guess and record it.

Final reply, under 350 words: for each picture, a list of what you had to GUESS because the notes did not say or were ambiguous, most important first. Also list anything in the notes that contradicted itself. Do not praise the notes.
```

## Step 9. Second stop

A fresh agent makes three designs from the finished pack. With one family, each design tries a different idea. With two, one family leads twice. With three or more, each design is led by a different one; if there are more than three, the owner chooses which.

**What they show** comes from the project: ask the owner which project, and read its own design notes. The designs are saved there. If there is no project, make a small poster and a simple app screen. Choose the words as carefully as the subject: ones that could have been printed on the references, never cheerful filler. A made-up brand and slogan can spoil a good design.

```text
Design something new in an existing visual style. The style is documented in a folder: PACK FOLDER
Start by reading START.md there and follow it exactly, including opening the images it lists. Read only that folder; ignore its tests/ and source/ subfolders. Do not change anything in it. Do not start other agents or use the web.

What to design: WHAT IT IS, ITS SIZE IN PX, AND WHAT IT MUST CONTAIN. None of the reference images shows this, and you must not copy any reference's picture or wording: take the method.

Make three versions: WHAT LEADS EACH ONE. Write to OUTPUT FOLDER as 1.html, 2.html, 3.html: self-contained HTML (canvas, SVG or CSS, inline JS, no network, fixed random seed). Render each:
RENDER.SH PATH OUTPUT FOLDER/1.html OUTPUT FOLDER/1.png WIDTH HEIGHT
Each page must fill exactly that size, with no margin.
Look at every PNG with the Read tool and check it against the checks in RULES.md and the "never" list in START.md. Do at most three render rounds per version.

Final reply, under 300 words: which rule or image most shaped each version; where the pack was unclear or missing something; which rules you broke and why. Do not praise the pack.
```

Fix what the agent found unclear. Then copy the pictures to `groups/NAME/`, and list them in the group file: `"designs": ["groups/NAME/1.png", "groups/NAME/2.png", "groups/NAME/3.png"]`. On the board, **Designs** in the tray shows them side by side and saves the pick and the reason in `preferred_design`. A `pick` of `none` means they would keep none. Between the board and the chat, get answers to:

1. Which would you keep, if any?
2. Why that one?
3. What is wrong with it, or with the others?

**Where the answers go:** the designs, the pick and how it should behave go to the project. What the owner says about the look goes in `intent.md` too, marked with the design it was about. Have the agent write to a folder outside the pack. Then copy designs with no project to `tests/designs/`.

## Step 10. Finished

The pack is finished when **both** are true:

- the blind rebuild passed, or the owner saw what failed and chose to go on, and
- the owner would keep one of the designs.

If they would keep none, put their reasons in `intent.md`, change the rules in `source/`, build, and do step 9 again with another fresh agent, after a new yes. If rules changed, the blind rebuild no longer counts for them: tell the owner, and ask whether to repeat it.

Tell the owner what the pack holds, what is still in `gaps.md`, and what you didn't check.

**If the group changes later,** leave the pack as it is. Add a line to `gaps.md` with the date and what was added or removed, and ask the owner whether to update the pack.

## From pack to working code

This starts when a project builds something in the style.

**What the pack hands over:** `specimens/`, small working pieces of code such as one scan window, each with a picture of how it should look, plus `RULES.md`. The project designs its own screens with them.

**When a piece is missing,** make it in the project first and get it working there. Then save a clean copy to `specimens/` with its picture and one line saying which images it comes from. Leave out everything about the project: names, screens, what it controls.

**Checking a build:**

1. Take a screenshot from the running app, not from a preview.
2. Put it beside the main images of the family that leads, and beside the design the owner picked. Look at both at full size.
3. List what was lost, and **what is too close a copy**: a picture, a layout or wording lifted from a reference. Both are faults.
4. Fix, and look again. At most three rounds.
5. Show the owner the last screenshot beside the references, with what you couldn't fix. **The owner decides whether the style survived.** Scores don't.

Write each round down in the project's design notes: the screenshot, what was off, what changed. Put what the pack failed to say in its `gaps.md`, and the owner's words about the look in `intent.md`.

## Tools

From `mood-board/`. They need macOS with Chrome and Swift.

| Command | Does |
|---|---|
| `swiftc -O tools/pixels.swift -o /tmp/pixels` | Builds the measuring tool |
| `/tmp/pixels measure FILE... --out DIR` | Colours, how much of each, line and edge figures. Writes `DIR/ID.json` |
| `/tmp/pixels crop IN OUT x0 y0 x1 y1 4` | Cuts out a part, enlarged 4 times with hard pixels |
| `/tmp/pixels compare REF FILE...` | How close two pictures are. 1 is identical |
| `tools/render.sh IN.html OUT.png WIDTH HEIGHT` | Turns a page into a picture. Needs full paths. Replaces an old picture |
| `python3 tools/board.py unread NAME` | Picked images with no reading yet |
| `python3 tools/pack.py check ../styles/NAME` | Copies the readings in, then lists holes in the notes, the facts and the written rules |
| `python3 tools/pack.py build ../styles/NAME` | Writes `RULES.md` and `DESIGN.md` from `source/` and `facts.json` |
| `python3 tools/pack.py page ../styles/NAME` | Writes `review.html` for the first stop |
