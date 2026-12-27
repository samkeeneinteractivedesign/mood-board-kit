---
name: read-images
description: Read an image or a group of images closely, covering how it is made, what it looks like, its mood and its wider context, and write a summary the owner can edit. Use when asked to analyse, describe, study or read an image, a reference, a screenshot or a style group.
---

# Read images

One **reading** per image, saved as `NAME.json` where the project keeps its readings. For images on the mood board, `mood-board/STYLE-PACK.md`, "Read the images", says where, and where a group's summary goes. Its parts stay separate: measured by a tool, seen in the picture, guessed, known from outside it, and the owner's own words.

Work through the images one at a time. Finish a reading before opening the next image.

## Steps

1. **Measure.** Run the project's measuring tool so that it writes its own file, and put the path to that file in `measured`, relative to the reading. Don't copy the numbers. Here the tool is `mood-board/tools/pixels.swift`, run with `measure FILE --out DIR`; its first lines say how. Open the file it wrote: colours you mention must be in it. With no tool, write `{"size": [w, h]}` and leave colours and percentages out of the whole reading.

2. **Look freely.** Open the whole image, then write `look`: what this thing is, what you notice first, where the eye goes next, what is odd. Plain prose, before you think about headings. Leave it as first written. Later steps correct it in their own fields.

3. **Look closely.** Cut out and enlarge every part holding small text, crossings, edges or detail. This step is done when you have seen each of those enlarged. Text you still can't read is "unreadable", never a guess at the word.

4. **Answer the seven headings** in `seen`. Each gets at least one note, even if it is "none here". Point to the spot with `at`, or set `whole` to true when the note is about the entire picture.

| Heading | Say |
|---|---|
| `colour` | How much of each, and its job. What the small ones are for |
| `layout` | Where things sit, how big they are, what is empty |
| `line` | Weight, ends, smooth or stepped, how dense |
| `type` | Kind of face, size, spacing, alignment, what is readable |
| `texture` | Grain, dither, pattern, blur, and their scale |
| `layers` | What covers what, and what happens where things overlap, text above all |
| `oddities` | What a tidy designer would clean up |

5. **Answer every question** in [questions.md](questions.md), then the owner's own, if they have any. They are in `mood-board/settings.md`, under "Your own questions". Each answer has a `state`:
   - `answered`, with a `basis`: `seen` (point to it), `guessed`, or `known` (name the source).
   - `not applicable`: the question makes no sense for this image.
   - `can't tell`: it makes sense, but the image doesn't show it, such as the sound of a film still.

   All three need a `text` with the reason. Say what is particular to this image: if the sentence would fit most images, look again.

6. **Keep, then check.** First run `python3 .claude/skills/read-images/check.py keep NAME.json`. It copies your first reply, untouched, to `first/NAME.json` beside it. It works once, so run it before you correct anything, and never edit the copy. Then run `python3 .claude/skills/read-images/check.py check NAME.json --questions .claude/skills/read-images/questions.md mood-board/settings.md`. Fix what it lists. Then reread each `seen` note against the image, and correct any the image doesn't bear out.

7. **Summarise** in `summary.ai`: one short paragraph covering what it looks like, how it feels and the wider context. Use only what the reading already holds, plus the owner's words, and keep a guess sounding like a guess. Leave `summary.owner` empty: only the owner fills it. Run the check again.

8. **For a group,** write `group.json` once every image has a reading: `{"images": ["NAME.json"], "summary": {"ai": "", "owner": ""}}`. `ai` is about three paragraphs: what the images look like together, how they feel, and the wider context. Say what they share, and name the ones that differ.

Show the owner the readings as soon as they are ready.

## The owner's edits

`summary.owner` wins over `summary.ai`. When it is empty, the AI's is used, and is still called the AI's. Get the one in force, labelled, with `check.py summary NAME.json`. If the notes change after the owner has edited, write a new `ai` and tell them. Their text stays as it is.

## Format

```json
{
  "image": "path/from/this/file.jpg",
  "made": { "by": "model name", "on": "2026-12-26" },
  "measured": "../measured/ID.json",
  "look": "",
  "seen": { "colour": [{ "note": "", "at": [[0, 0, 100, 40]] }], "texture": [{ "note": "none here", "whole": true }] },
  "questions": { "leaves_open": { "state": "answered", "basis": "guessed", "text": "", "at": [] } },
  "owner": [],
  "summary": { "ai": "", "owner": "" }
}
```

`measured` is a path to the tool's file, or `{"size": [w, h]}` with no tool. Older readings hold the measurements themselves, and have no copy in `first/`. That copy has no summary, because the summary is written from the corrected notes. `at` holds boxes, each `[left, top, right, bottom]` in pixels of the image. `owner` holds the owner's words about this image, exactly.
