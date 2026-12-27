# Exact values

Shares are of the whole image file. The japan05 file is a photo with a border, so its page shares are higher.

## Colours

Choose one row and stay in it. Don't mix rows.

| From | Paper | Black | Main colour | Second accent |
|---|---|---|---|---|
| japan03 | {{paper-cream}}, {{paper-cream-share}}% | {{ink-blue-black}}, {{ink-blue-black-share}}% | {{block-red}}, {{block-red-share}}% | none |
| japan07 | {{off-white}} | {{warm-black}}, {{warm-black-share}}% | {{sky-orange}}, {{sky-orange-share}}% | {{accent-green}}, {{accent-green-share}}% |
| japan05 | {{paper-tan}} | {{title-black}} | {{panel-teal}}, {{panel-teal-share}}% | {{accent-yellow}}, {{accent-yellow-share}}% |
| japan04 | {{sign-paper}}, {{sign-paper-share}}% | {{sign-black}} | {{sign-blue}}, {{sign-red}} and {{sign-yellow}}, each about 4 to 7% | none |
| swiss | {{poster-grey}} | {{poster-black}} | {{poster-blue}} | {{poster-red}} and {{poster-yellow}}, about 5% each |

- The paper is always warm or greyed, never pure white. The black is always tinted, never pure black. The one exception is japan06.
- Japan07 also has a quiet title: {{quiet-title-red}} on {{sky-orange}}, {{quiet-title-share}}%. It is so close to the orange that it doesn't count as the second accent. It is hard to read. Use it only for decoration.
- The rows for japan04 and swiss have three colours sharing the work. The rule about a tiny second accent belongs to the other three.

## Type

| Part | Value |
|---|---|
| Title | Drawn shapes, or the heaviest, squarest face there is. Strokes {{title-stroke}} at 550 px wide. {{title-height}} |
| Small text | Thin and even, strokes {{small-stroke}} at 550 px wide, or a light geometric sans. Letters {{small-height}} |
| Letter spacing | Title tight. Small text wide |
| Columns | Vertical Japanese reads right to left. Latin blocks are flush left |

## Lines

| Part | Value |
|---|---|
| Frame round a picture | {{frame-line}}, square corners |
| Page frame round signs | {{hairline}} |
| Detail cut out of a shape | {{gap-line}} |
| Outline of a built sign | {{sign-outline}} |

## Interface parts

**Every value here is a guess.** No image shows a control.

| Part | Guess |
|---|---|
| Screen margin | {{ui-margin}} |
| Panel | One flat colour, square corners, frame {{ui-frame}} |
| Button, cut shapes | A solid black or coloured block with paper-coloured text. No outline, no shadow |
| Button, built signs | A flat block with a {{ui-outline}} black outline and a flat black side |
| Pressed or chosen | Swap ink and paper. If the main button is already a solid block, give the chosen row a different sign too, such as the tilted strip |
| Figures people scan, such as times | {{ui-figure}}, in the small text's face. The one size allowed between title and small text |
| Text on a coloured block | Small text in black ink. Paper-coloured text only at title size |
| Touch size | At least {{ui-touch}} |
| Title | {{ui-title}} |
| Running text and labels | {{ui-body}} and {{ui-small}} |
| Grain | On big blocks only, never behind running text |
