# Example: Japan Style

A finished style pack made with this kit, from nine pictures: Japanese posters, covers and shop signs that mostly look like the 1920s to 1940s, plus a pair of Swiss posters.

![A frog poster and app screen, with a haiku in Japanese](tests/designs/1b.png)

**The pictures it was made from aren't here.** Most are other people's work and some are still on sale, so the kit can't pass them on. Your own packs keep them, in `refs/`, with close-ups in `crops/`. That makes this example for reading, not for designing from: `START.md` tells a chat to open the pictures first, and `pack.py check` will say they're missing.

## Where to look

| File | What it shows |
|---|---|
| `group.json` | The pick: the owner's reasons, Claude's suggestions, and what was turned down |
| `readings/` | What Claude saw in each picture |
| `findings.json` | The seven findings the owner checked at the first stop |
| `intent.md` | The owner's own words, typos included |
| `RULES.md`, `DESIGN.md` | How to draw in the style, built from `source/` and `facts.json` |
| `tests/RESULTS.md` | The blind rebuild: scores, mistakes and fixes. The rebuilt pictures are left out, since they are close copies |
| `tests/designs/` | Three designs by a fresh chat, for a made-up swimming pool. `1b` is the one the owner kept, after its words were rewritten |
| `gaps.md` | What is unknown, untested or doubtful |

The frog's words are Bashō's haiku from 1686: "old pond / a frog jumps in / the sound of water". No Japanese speaker has checked the lettering yet.

## The pictures

What each one is, as far as is known. Dates marked "about" are guesses.

| Name | Picture |
|---|---|
| `japan01` | A recent book cover about Japanese shop signs of the 1920s and 30s |
| `japan02` | A blue chrysanthemum pattern, about 1900 |
| `japan03` | A magazine cover with a samurai, about 1930 |
| `japan04` | Electric shop signs, about 1930, on a spread from a newer book |
| `japan05` | A children's science magazine, September 1946 |
| `japan06` | Sheet music with a woman's face, about 1930 |
| `japan07` | The cover of [Japan Moderne](https://letterformarchive.org/shop/japan-moderne-advertising-design-gems-from-the-1920s-and-30s/), a postcard set from Letterform Archive |
| `japan08` | Twenty postcards of the same kind, photographed together |
| `swiss` | Two Zurich concert posters, 1959, probably by Josef Müller-Brockmann |
| `bauhaus` | A poster about the Bauhaus. Turned down |
