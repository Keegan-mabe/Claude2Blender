# Callouts and type

## Style (approved)
Key phrase, underlined. The underline continues as a line to the part and ends in a **round dot** on it. A small line sits under. IBM Plex Sans, white, soft shadow.

## Rules
- Text never covers the product and never leaves the frame.
- 1-2 s longer than feels necessary. The tool warns under 2 s of full visibility.
- Highlight words in step with the motion they describe.
- Real names and real claims only.
- Composite in 2D after rendering, so wording changes cost minutes.

## Make them

`callouts.json`:
```json
{
  "end": 1866,
  "font_title": "C:/path/IBMPlexSans-SemiBold.ttf",
  "font_body": "C:/path/IBMPlexSans-Regular.ttf",
  "callouts": [
    {"title": "Six degrees of freedom", "sub": "Programmable movement.", "object": "Knob", "offset": [0, 0, 0.012],
     "start": 306, "end": 470, "anchor": [0.055, 0.86], "side": "right"}
  ]
}
```
`object` + `offset` (object space) is the point the dot sits on. `anchor` is the text's top-left as a fraction of the frame, measured from bottom-left. `side` is which end of the underline the line leaves from: `right` when the part is to the right of the text. `"align": "right"` anchors the right edge instead.

```powershell
blender -b film_copy.blend --python <skill>\scripts\tools\track_points.py -- callouts.json
```
```powershell
blender -b --factory-startup --python <skill>\scripts\tools\callouts.py -- callouts.json frames\ check.png 1280 400
```
```powershell
blender -b --factory-startup --python <skill>\scripts\tools\callouts.py -- callouts.json frames\ film.mp4 2560
```

Check a still for each callout first. The tool assumes 16:9; for vertical see [../../post/vertical-cut.md](../../post/vertical-cut.md).

## On finished stills
`scripts/tools/callout_stills.py boards.json` (Pillow; the JSON shape is in the script). Positions are image pixels, any aspect. Use dark ink on light sets, white on dark. Check every dot at full size: it is easy to land on the neighbouring part. Worked example (AXIOM): `Renders/5B_v8/callouts/boards.json` in the project root (key features, interaction points, CMF-T; wording from the user's own decks).
