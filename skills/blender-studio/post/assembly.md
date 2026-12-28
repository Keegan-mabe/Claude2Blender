# Assembly

1. Frames → video with callouts: [../animation/callouts-and-type/callouts.md](../animation/callouts-and-type/callouts.md). Text is composited in the Standard view transform so the render's grade is not applied twice.
2. Preview at 720p first (every frame or every second one), then full size.
3. Sound: [sound.md](sound.md). Mux without re-encoding picture (`-c:v copy`, AAC 256k).
4. The user edits in Premiere: export a timeline XML with each sound effect as its own clip and markers at beats.
5. Version names in plain words ("glitch fixed", "sound E"). Never overwrite the previous cut.

Without callouts:
```powershell
ffmpeg -framerate 24 -i frames\f%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 film.mp4
```
