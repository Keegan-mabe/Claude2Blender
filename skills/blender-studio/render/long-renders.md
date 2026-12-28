# Long renders that survive

## Resumable
- One PNG per frame or shot; skip finished ones.
- Write `.part`, then rename (`render.still` does this).
- To redo a file, move the old one aside. Do not delete.

```powershell
$env:OUT="C:\path\frames"; $env:RANGE="0-1866"; & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b "C:\path\film_copy.blend" --python "<skill>\scripts\tools\render_frames.py"
```

## Detached
A batch started as an agent background task dies with the session. Write a `.cmd` file and open it detached:

```bat
@echo off
title Render (close this window to stop)
cd /d "%~dp0"
echo Finished frames are skipped, so you can close this and run it again later.
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b "film_copy.blend" --python "render_frames.py"
pause
```
Launch with `explorer.exe C:\path\render.cmd`. They get a window they can close.

## Watch
```powershell
Get-CimInstance Win32_Process -Filter "Name='blender.exe'" | Select-Object ProcessId, CreationDate, CommandLine
```
Check for orphan processes after stopping a batch: an old script kept rendering once.

## Before walking away
- First frame of every section checked at full size.
- Progress command given to the user.
- PC will not sleep.
- One render per GPU at a time; tests during a batch slow both.
