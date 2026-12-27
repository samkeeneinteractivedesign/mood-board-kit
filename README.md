# Mood-board kit

Put images you're drawn to in a folder, sort them on a board, pick the ones that belong together, and have Claude turn them into a **style pack**: notes, rules and close-ups that a fresh chat can design from without guessing.

It's an experiment, shared as an example of what's possible. Take it apart and change it.

![The whole board from further back: sixteen posters, app screens and close-ups, each with a title and tags](docs/full-board.png)

*Everything you're drawn to, on one page.*

![The board with a style group called Japan Style open: posters of a frog, a sign and a diver, with the picked images in a tray along the bottom](docs/board.png)

*Pick the pictures that belong together.*

![Four designs side by side under the question "Which would you keep?", with the fourth one picked](docs/designs.png)

*Claude designs something new in the style, and you choose what to keep.*

![A drone synth screen in two states: a black cicada on an orange panel with its wings folded, then with one wing swung out past the panel's edge](examples/japan-style/tests/designs/4.png)

*The same style as an audio app. Pulling the cicada's wing opens the sound. It's a picture, not a working app. The words are Bashō's: "stillness / sinking into the rocks / the cicada's voice". No Japanese speaker has checked them yet.*

The board here is filled with designs made in the style, and close-ups of them, because the pictures it was learned from are other people's work. See [the example](examples/japan-style/README.md) for how it was made.

## What you need

- A Mac, with Python 3 and Swift. If you don't have them, run `xcode-select --install`.
- [Claude Code](https://claude.com/claude-code), for tagging, reading images and making style packs. The board works without it.
- Google Chrome, for the test pictures in a style pack.

## Make a board

1. Put pictures in `images/`. Subfolders are fine. JPEG, PNG, GIF, WebP and AVIF work.
2. Double-click `open-board.command`. If macOS blocks it, run `./open-board.command` in Terminal.
3. Press **Scan new**.

Add more pictures whenever you like and press **Scan new** again. It looks only at file names:

- A name it hasn't seen is added.
- A renamed file counts as new.
- A changed picture under the same name isn't noticed. Rename it.

The board keeps its own copies, so nothing you do on it changes `images/`. Untick **Keep on board** to take an image off. **Show removed** brings it back into view, and scanning won't add it again.

To make the board searchable by more than file name, open this folder in Claude Code and say:

> Tag the new images

Reload the board when it's done. Edit the tag headings in `mood-board/settings.md`.

## Make a style pack

1. Press **Pick a style group**, give it a name, and click the images that belong together. Five to fifteen is a good start.
2. Press **Done picking** and answer three short questions: what drew you in, what must survive, and what is there by accident.
3. Open this folder in Claude Code and say the line the board shows you:

> Follow mood-board/STYLE-PACK.md for the group NAME

Claude reads every image closely, checks twice with you, and tests its own notes by having a fresh chat rebuild your images without seeing them. It takes a while and uses a fair amount of your Claude plan. The result is in `styles/NAME/`.

To see what you get, look at [the example](examples/japan-style/README.md).

Then ask for something new in that style:

> Design a poster in the style in styles/NAME. Start at its START.md.

To come back to a group later, press **View or pick a style group**. To add or take out images then, press **Change pictures** first.

## Good to know

- **You're the judge.** Scores and checklists have passed rebuilds that had lost the feeling. Look at the pairs yourself, for what got lost and for what is too close a copy.
- **Stills only.** It can't measure movement or hear sound.
- **Your images stay on your computer**, except that Claude sees the ones you ask it to read. Git ignores your images and everything made from them, since they are often other people's work. Credit the makers if you show them.

## What's where

| | |
|---|---|
| `images/` | Your pictures |
| `styles/` | Finished style packs |
| `examples/japan-style/` | A finished pack to read, without its source pictures |
| `mood-board/STYLE-PACK.md` | The recipe, step by step |
| `mood-board/settings.md` | Your tag headings, rules and questions |
| `.claude/skills/read-images/` | How Claude reads an image, and the questions it asks |
| `GLOSSARY.md` | What the words mean |

## Licence

MIT. See [LICENSE](LICENSE). It covers the kit, not the pictures you put in it.
