# Building in a window the user can watch

The user wants Blender open to play the animation live.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" "C:\path\copy.blend" --python "<skill>\scripts\tools\live_bridge.py" -- "C:\path\private_bridge_folder"
```

- Drop `name.py` into the bridge folder; `name.log` appears with output and `OK` or `FAILED`.
- It runs any `.py` placed there with the user's rights: use a private folder.
- One change per script, then say which frames to play.
- Save numbered copies (`film_v07_stage3.blend`). Never the source.
- If a Blender MCP add-on is connected, that works too.
- Headless (`blender -b`) for renders and checks; the window is for the user's eyes.
