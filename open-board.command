#!/bin/zsh
# Double-click to open the mood board. Close this window to stop it.
cd "${0:A:h}/mood-board" && exec python3 tools/board.py serve
