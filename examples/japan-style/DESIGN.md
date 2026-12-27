*Built by pack.py. Don't edit this file: edit source/DESIGN.md or facts.json, then build again.*

# Exact values

Shares are of the whole image file. The japan05 file is a photo with a border, so its page shares are higher.

## Colours

Choose one row and stay in it. Don't mix rows.

| From | Paper | Black | Main colour | Second accent |
|---|---|---|---|---|
| japan03 | #FAF3DB, 64.59% | #1B222B, 6.48% | #DA5341, 24.65% | none |
| japan07 | #F2E4D2 | #1C1912, 53.83% | #EA6229, 32.99% | #3BAB64, 1.3% |
| japan05 | #DCC1A4 | #2B2B2A | #629589, 38.42% | #E9A22C, 1.84% |
| japan04 | #E3D4C2, 62.77% | #3C3229 | #4C7A9C, #EB4A33 and #E4AB59, each about 4 to 7% | none |
| swiss | #DAD4CB | #222325 | #01598C | #ED033B and #EDC302, about 5% each |

- The paper is always warm or greyed, never pure white. The black is always tinted, never pure black. The one exception is japan06.
- Japan07 also has a quiet title: #CC3229 on #EA6229, 3.28%. It is so close to the orange that it doesn't count as the second accent. It is hard to read. Use it only for decoration.
- The rows for japan04 and swiss have three colours sharing the work. The rule about a tiny second accent belongs to the other three.

## Type

| Part | Value |
|---|---|
| Title | Drawn shapes, or the heaviest, squarest face there is. Strokes up to 40 px at 550 px wide. 8 to 21% of the page height |
| Small text | Thin and even, strokes about 3 px at 550 px wide, or a light geometric sans. Letters 2 to 4% of the page height |
| Letter spacing | Title tight. Small text wide |
| Columns | Vertical Japanese reads right to left. Latin blocks are flush left |

## Lines

| Part | Value |
|---|---|
| Frame round a picture | 3 to 5 px, square corners |
| Page frame round signs | 1 px |
| Detail cut out of a shape | 4 to 6 px |
| Outline of a built sign | about 10 px |

## Interface parts

**Every value here is a guess.** No image shows a control.

| Part | Guess |
|---|---|
| Screen margin | 24 px |
| Panel | One flat colour, square corners, frame 3 px |
| Button, cut shapes | A solid black or coloured block with paper-coloured text. No outline, no shadow |
| Button, built signs | A flat block with a 4 px black outline and a flat black side |
| Pressed or chosen | Swap ink and paper. If the main button is already a solid block, give the chosen row a different sign too, such as the tilted strip |
| Figures people scan, such as times | 26 px, in the small text's face. The one size allowed between title and small text |
| Text on a coloured block | Small text in black ink. Paper-coloured text only at title size |
| Touch size | At least 44 px |
| Title | 56 px or more |
| Running text and labels | 17 px and 13 px |
| Grain | On big blocks only, never behind running text |
