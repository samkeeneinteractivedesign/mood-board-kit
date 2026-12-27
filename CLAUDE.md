# Mood-board kit

Turns pictures someone is drawn to into a style they can design and build with. Read `mood-board/settings.md` first: the owner's rules apply to everything here.

- **"Tag the new images":** from `mood-board/`, `python3 tools/board.py untagged` lists them. Open each picture. Use tags from `python3 tools/board.py tags` where they fit, and leave a heading out when it doesn't. Add one specific idea worth borrowing as `takeaway`. Write it all to one JSON file outside the repo, then run `python3 tools/board.py describe FILE`. Never edit `board.json` by hand.
- **"Follow mood-board/STYLE-PACK.md for the group NAME":** makes a style pack.
- **Designing in a finished style:** start at `styles/NAME/START.md`.

`images/` belongs to the owner. Never change, rename or delete anything in it. Words are defined in `GLOSSARY.md`.
