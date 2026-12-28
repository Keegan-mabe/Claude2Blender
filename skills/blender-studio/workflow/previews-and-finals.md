# Previews, then finals

## Stills: five gates

1. **Look first.** Open a copy, list cameras, collections, materials. Report anything surprising.
2. **A few previews** (`render.settings("preview")`, about 960-1600 px) on a contact sheet (`tools/contact_sheet.py`). **Wait for approval.**
3. **Preview everything**, check every frame yourself, fix, show the sheet.
4. **Time one final frame**, multiply by the count, say it. **Wait** if it is more than a few minutes.
5. **Render resumably** ([render/long-renders.md](../render/long-renders.md)), then open the finals and check them.

If the user already said "go for all of the renders", gates 2 and 4 become a short heads-up with the time, not a stop. Check your own previews either way.

## Animation

1. Storyboard approved ([storyboard.md](storyboard.md)).
2. Build in a visible Blender window so they can scrub and play ([live-blender.md](live-blender.md)).
3. They play it; take notes.
4. One test frame per shot at final settings; time them (use the slowest).
5. Low-resolution full playblast or every-other-frame preview with sound timing.
6. Long render, only after they know the hours.

## While something long runs

Give them a command that shows progress, and the estimate:

```powershell
(Get-ChildItem "C:\path\to\frames" -Filter *.png).Count
```
