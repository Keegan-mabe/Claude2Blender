# Claude2Blender

A sidebar in Blender's 3D viewport for working with Claude. Write a prompt,
pick what you want changed, select objects or faces, attach reference photos,
and press **Generate with Claude**. Claude's change shows up for review, and
nothing runs until you press **Apply**. Every applied change goes into a
History with Undo and Redo.

What it can do (v0.8.3):

* **Material matching.** Select an object, or faces in Edit Mode, add a photo
  of a material, and Claude builds a photorealistic shader for exactly that
  selection. Preview it on the real object, refine it ("more matte", "grain
  50% smaller"), then apply.
* **Environment matching.** Add a reference photo and Claude recreates its
  lighting, background and studio look as real, editable Blender lights, a
  procedural world and a backdrop. Nothing is a picture pasted behind your model.
* **Composition matching.** Claude matches a reference's camera angle and
  arrangement, including exploded views of multi-part products.
* **Allowed changes.** Toggles decide what Claude may touch (for example
  lighting and background but not the camera). Anything outside them is taken
  back automatically.
* **Studio tools (new in 0.8).** Measured lighting match from a reference
  (a background basis render plus a least-squares fit), tuned product material
  presets, notes and a storyboard, a background render queue with QA and
  delivery packs, a paired localhost companion page for pasting reference
  images, and an optional Codex backend next to Claude.
* **Render Finish (new in 0.8.3).** A second, optional add-on: render a shot
  once with its passes, then relight (LightMix), grade, add LUTs and effects as
  Looks and export them in seconds, without rendering again.
* **Claude Code skills (new in 0.8.3).** Blender skills for Claude Code (product
  studio, Blender 5.x craft, launch films and more), plus short Blender 5.x
  notes and real-world material values built into every Generate request.
* **Safe by default.** Claude never runs code on its own. Preview flips between
  **Original** and **Proposed**, Preserve Geometry stops accidental mesh edits,
  and every change can be undone.

It uses **your own Claude Code sign-in**, so usage counts against your Claude
plan. No API key is needed.

Made by **[Keegan O'Neill](https://www.keegan-oneill.com)** and **[Ben Trost](https://www.bentrost.site)**.
See more of our work at **[keegan-oneill.com](https://www.keegan-oneill.com)** and
**[bentrost.site](https://www.bentrost.site)**.

---

## Quick start

These are the short steps. If you're handing this to an AI assistant to help
you set it up, point it at this section and *Troubleshooting* below.

1. Install **Blender 5.0 or newer** from https://www.blender.org/download/.
2. Install **Claude Code** and sign in, in Terminal (macOS/Linux) or PowerShell (Windows):
   * macOS / Linux: `curl -fsSL https://claude.ai/install.sh | bash`
   * Windows: `irm https://claude.ai/install.ps1 | iex`
   * Then open a new terminal, run `claude`, type `/login` and sign in.
3. Download [`dist/claude2blender-0.8.3.zip`](dist/claude2blender-0.8.3.zip). Don't unzip it.
4. In Blender: **Edit → Preferences → Add-ons → ⌄ (top right) → Install from Disk…**,
   pick the zip and tick **Claude2Blender**.
5. **Preferences → System → Network → Allow Online Access**: turn it on.
6. **Preferences → Add-ons → Claude2Blender** (click the arrow to expand it) →
   **Check Claude Code**. It should say it found Claude Code and you're signed in.
7. In the 3D viewport press **N**, open the **Claude** tab, select an object,
   type `brushed copper` and press **Generate with Claude**. Review, then **Apply**.

### Troubleshooting

| What you see | What to do |
| --- | --- |
| The zip won't install / "requires Blender 5.0" | Update Blender to 5.0 or newer. |
| "Enable Blender Online Access before contacting a backend" | Step 5 above. |
| "Backend CLI not found" | Run `which claude` (macOS/Linux) or `where claude` (Windows) and paste the path into **Claude Code CLI** in the add-on preferences. |
| "Not signed in" | Run `claude` in a terminal and type `/login`. |
| Usage or rate limit message | You've hit your Claude plan's limit; wait and retry. |
| Nothing changes after Generate | That's by design: press **Preview** to look, **Apply** to keep. |
| Panel looks old after updating | Quit and reopen Blender (it says so in the add-on preferences). |

## Privacy and safety

* **What leaves your computer:** only what Claude Code sends to Anthropic when
  you press Generate: your prompt, a text description of the selected objects
  and scene (names, sizes, transforms, materials), recent change summaries and
  your reference images. It goes through your own Claude Code sign-in, under
  your own Anthropic account and its terms. Nothing is sent anywhere else. There
  is no telemetry, analytics or update check.
* **No keys or passwords are stored.** The add-on never reads your Claude login.
  By default it hides `ANTHROPIC_API_KEY` from Claude Code so your subscription
  is used instead of a billed key.
* **Claude can't run anything on its own.** Its code is staged for you to review,
  and runs only when you press **Apply**. During Generate, Claude can only read
  your reference image folders. It has no shell, no web access and no MCP servers
  except the add-on's own small read-only helper.
* **Files it writes:** temporary files in Blender's extension folder, and, for a
  saved `.blend`, a `<name>.c2b` folder beside it that holds the conversation,
  notes, storyboard and pasted reference images. **Delete or leave out that
  folder if you share your project folder** and don't want to share those.
* **The companion page** (optional) runs only on `127.0.0.1` (your own computer)
  and needs a pairing key from Blender.

---

## Requirements

* **Blender 5.0 or newer.** Version 0.8 needs Blender 5 (it won't install on
  4.x; use v0.5.0 from the git history for older Blender). Tests run on 5.3.
* **Claude Code**, Anthropic's official command-line tool, signed in with a
  Claude **Pro, Max, Team or Enterprise** plan (or an Anthropic API key, if you
  prefer pay-as-you-go).
* macOS, Windows or Linux. Clipboard paste of reference images was first run on
  Windows; the macOS path is covered by a stand-in test, and
  `C2B_CLIPBOARD=1 blender -b --factory-startup --python tests/test_v08.py`
  checks it against the real Mac clipboard.

## Install

1. **Download** `claude2blender-0.8.3.zip` from the [`dist/`](dist/claude2blender-0.8.3.zip)
   folder of this repository (open the file, then press the download button). Don't unzip it.
2. In Blender, open **Edit → Preferences → Add-ons**.
3. Click the **⌄** menu at the top right and choose **Install from Disk…**.
4. Pick the zip you downloaded, and make sure **Claude2Blender** is ticked.
5. Go to **Preferences → System → Network** and turn on **Allow Online Access**.
   Generate refuses to start without it, because it runs Claude Code, which
   talks to Anthropic.
6. In the 3D viewport press **N** and open the **Claude** tab.

To update, install a newer zip the same way and restart Blender. To remove it,
uninstall **Claude2Blender** in Preferences. Neither step changes any `.blend` file.

## One-time Claude Code setup

1. Install Claude Code (full instructions: https://code.claude.com/docs/en/setup).
   * macOS / Linux, in Terminal: `curl -fsSL https://claude.ai/install.sh | bash`
   * Windows, in PowerShell: `irm https://claude.ai/install.ps1 | iex`
2. Open a new terminal, run `claude`, type `/login` and sign in with your
   Claude account. You can close it afterwards.
3. In Blender, go to **Preferences → Add-ons → Claude2Blender** and press
   **Check Claude Code**. It should say it found Claude Code and that you're
   signed in. If Blender can't find it, paste the path from `which claude`
   (macOS/Linux) or `where claude` (Windows) into **Claude Code CLI** there.

The copy of Claude Code that ships inside the Claude Desktop app can't be used;
install the command-line version as above.

### Try it

1. Add a cube (or open any scene), select an object.
2. In the **Claude** tab, leave the mode on **Material**, type
   `brushed copper` and press **Generate with Claude**.
3. When the card says *Staged for review*, press **Preview** to see it, then
   **Apply**. Press **Undo** in History to take it back.

---

## Using it

1. **Open the panel.** Press **N** in the 3D viewport and choose the **Claude**
   tab. (If you also use the optional Blender MCP add-on with Claude Desktop, its
   connection status shows at the top. See *Claude Desktop fallback* below.)
2. **Mode.** *Material*, *Environment* or *Composition* Match. The mode tells
   Claude what kind of change you want and what it must leave alone. In
   Environment and Composition, an **Allowed** line under the mode shows what
   Claude may change. Click it to open the toggles (see below).
3. **Prompt.** Type in the field, or press the pencil for a wider editor.
4. **Selection.** Select objects in Object Mode, or press **Tab** and select faces
   to target a region of a mesh. The panel shows what will be sent.
5. **References.** Press **Add Images** (or drop images onto the sidebar). Set each image's role (Material, Environment, Composition,
   Product) and add an optional note. Thumbnails are kept outside your `.blend`.
6. **Preserve Geometry** is on by default. See below.
7. **Generate with Claude.** Claude gets your prompt, the mode, the selected
   objects (dimensions, transforms, materials), any selected faces, a short list
   of the other objects in the scene, recent History, and your reference images.
   The status box goes through *Connecting*, *Processing* (for example "Looking
   at brushed.png…"), then *Completed* or *Failed*. Blender stays usable the
   whole time, and **Cancel** stops the request. When it finishes, a compact
   card shows the operation, the target object, the time taken and whether the
   change is *Staged for review*, *Applied*, *Undone* or *Discarded*, with
   **Review Code** and **Apply** buttons. Claude's explanation is folded
   under **Details**. Errors, and questions Claude needs you to answer, always
   stay visible.
   * **Follow-ups:** after the first result the button becomes **Refine with
     Claude**. Type what to change ("a bit darker", "only the top face") and
     press it again. Claude continues the same conversation. Turn off **Continue
     conversation**, or press **+**, to start fresh.
   * **Fallback (optional):** **Copy for Claude Desktop** copies a message to
     paste into Claude Desktop, for people who use the Blender MCP add-on.
8. **Review & Apply.** Claude stages its change in the panel instead of running
   it. **Preview** shows it on the real object (see below), **Review Code**
   shows the Python, then **Apply** or **Discard**.
9. **Undo / Redo / History.** Every Apply goes into **History** (last 10). See below.

### Visual material matching

1. Select the target. In **Object Mode** the selected objects get the material.
   In **Edit Mode** (face select) only the selected faces get it, and every other
   face keeps its slot and material.
2. In **References**, press **Add Images** (or drop photos on the sidebar). Leave
   the role as *Material* and add a note if useful ("ignore the colour, match
   the finish").
3. Mode **Material**, a short prompt ("Recreate this for a product render"),
   then **Generate with Claude**.

Claude receives the photo itself, not just its name. It analyses colour
(compensating for lighting), roughness and how it varies, metallic vs
dielectric, specular, coat, anisotropy, grain/bump scale and visible pattern.
It then builds a Principled BSDF material with procedural detail sized to your
part. Since CAD meshes often have no usable UVs, it uses Object/Generated
coordinates, and the photo is only used as a box-projected image texture when
a pattern can't be made procedurally. Large photos are downsized to 2048 px, and
EXR/HDR/TIFF/TGA/BMP files are converted, in a separate background Blender
process, so the interface doesn't freeze.

The completion card shows a colour swatch, the material name, roughness and
metallic, and a one-line surface description. When a procedural material can't
reproduce the photo exactly (a specific wood figure, a print, a logo), the card
says **Needs texture maps for an exact match** or **Approximate match** and why.
That warning stays visible. Claude's full technical notes are under
**Details**.

**Refining:** type a follow-up such as "make the surface more matte", "reduce
the grain size by 50%", "make the black slightly warmer, keep everything else"
or "match the reference more closely", then press **Refine with Claude**. Claude
gets the current node tree of the target's material and your reference images
again, changes only what you asked, and keeps the material's name.

**How targeting stays exact:** Claude's code doesn't assign materials itself. It
calls `assign_material(mat)`, which the add-on provides:
* Face targets: the material is added as a slot if needed, and only the selected
  faces point at it. A mesh with no materials first gets an empty slot 0, so
  unselected faces keep "no material".
* Object targets: the selected objects' slots get the material. If an object
  shares its mesh with unselected objects (linked duplicates), it gets an
  object-level override so the others don't change.
* Face targets on a mesh shared by linked duplicates can't be isolated, because
  the faces are the same data. The panel warns you when that happens.

### Choosing the model

Under **Backend** in the panel (and on the companion page, and in Preferences) a
**Model** dropdown picks which model answers the next request:

- **CLI default** passes no model, so Claude Code uses its own default.
- **Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5** for Claude. Which ones you can
  use depends on your plan.
- **Custom…** sends any other name you type (an alias such as `opus`, or a full id).

The choice is remembered per backend. Each answer in the conversation shows the
model that gave it. If the CLI rejects a name the card says so and nothing is
staged. The list lives in `claude2blender/models.json`; edit it to add a model
without a code change.

### Studio presets

In Material mode, pick a preset from the dropdown under the mode (white dry-blast ABS, soft-touch
black, vulcanized black, TPE, dot-grid rubber, brushed steel, scuffed copper, clear resin, PCB, glass,
aluminium and more) and press **Use Preset**. No Claude call is made; the change is staged so you can
Preview, Apply and Undo it like any other. Presets use texture packs when **Texture Library** in the
add-on preferences points at them; otherwise they use procedural grain.

### Studio styles

In Environment mode, pick **Dark studio**, **High-key white** or **Colour gradient** and press
**Use Style**: tuned lights placed around your product relative to the camera and sized from the
product, a studio world and a floor or sweep. No Claude call is made, and the change is staged for
Preview / Apply / Undo like any other. Your own lights are never changed. Sample renders:
`tests/real_results/style_*.png`.

### Measured lighting match

In Environment mode, add a reference photo and press **Measure Lighting from Reference**. A
background Blender renders a temporary copy of your scene under 25 soft test lights, a least-squares
fit finds how strong and what colour each must be to reproduce the photo's shading, and the lights
that matter are staged as real area lights for Preview / Apply / Undo. Your file is not changed while
it measures. It matches light direction, balance and colour, not the camera or props. Side by side:
`tests/real_results/refmatch_reference.png` vs `refmatch_matched.png`.

### Environment matching

1. Mode **Environment**. Add a reference photo (role *Environment*).
2. Check **Allowed** under the mode. By default Lighting, World and Backdrop are
   on, and Camera, object Positions/Rotations/Spacing and Output are off, so
   your product and camera stay exactly where they are.
3. Prompt, for example "Match the lighting and background of this photo", then
   **Generate with Claude**.

Claude looks at the photo and works out the key light direction and how soft it
is (from shadow edges), fill and rim lights and their ratios, shadow density,
the background colours or gradient, whether there is a visible floor or sweep,
brightness and contrast, the shape of reflections (softboxes, strip lights) and
atmosphere. It then builds that with real elements, through helper functions
the add-on provides:

* **Lights** (`C2B Key`, `C2B Fill`, `C2B Rim`, …): area, spot, point or sun
  lights aimed at your product. Their size and distance are set from your
  product's real dimensions.
* **World** (`C2B Studio World`): a procedural gradient. The background the
  camera sees can differ from the light the world adds. Your own world is kept,
  and Undo brings it back.
* **Backdrop** (`C2B Backdrop`): an infinity-cove sweep or floor under the
  product, with a matte material.
* **Exposure and contrast**: view transform, look and exposure. Output
  resolution and the render engine stay as they are unless you allow Output.

Everything new goes into a **Claude2Blender Studio** collection. Refinements
look things up by name and update them, so asking for "softer shadows" five
times never gives you five key lights. Nothing is ever deleted: a light the new
look doesn't need is hidden instead.

It works with EEVEE and Cycles. Softness comes from light size, not engine
tricks, and the engine isn't switched. When an exact match would need the
original HDRI or a photographed backdrop, Claude builds the closest procedural
version, and the card says **Needs an HDRI or textures to match exactly** and
why.

The completion card lists one line each for lighting, world, backdrop, camera,
objects and render, for example "Large soft key upper left, 3:1 fill, cool rim".

### Composition matching

1. Mode **Composition**. Add a reference (role *Composition* or *Product*).
2. **Select the parts that may move.** By default only selected objects may move;
   turn on **Full assembly** to let Claude arrange everything. Lighting is off
   by default in this mode.
3. Prompt, for example "Recreate the camera angle and exploded arrangement".

Claude reads the camera elevation and side, perspective (which tells it the
focal length), framing, the product's orientation and, for exploded views, the
axis, order and gaps. It identifies the parts in the photo with your objects by
name, size and position, and arranges **your existing objects**. It never adds
replacement objects. It adjusts your scene camera (or creates `C2B Camera` if
there is none) and frames the parts for your current output aspect.

Positions are estimates from one image. Refine them with follow-ups: "increase
the spacing between the exploded components", "rotate the camera slightly to
the left", "match the reference camera angle more closely".

**Parented parts:** moves are made in world space through the parent's matrix.
Only location and rotation are written, never scale, parenting or the parent
inverse, so a child (a screw on a lid) moves rigidly with its parent and nothing
is distorted. The change summary says when children follow their parent.
Re-parenting is always blocked.

### Allowed changes

| Toggle | What Claude may do | Environment | Composition |
| --- | --- | --- | --- |
| Lighting | create/adjust lights, exposure, contrast, engine light settings | on | off |
| World | world background and lighting, transparent film | on | off |
| Backdrop | create or resize a backdrop/floor and its material | on | off |
| Camera | move the camera, lens, depth of field, active camera | off | on |
| Positions | move the movable objects as a group | off | on |
| Rotations | rotate the movable objects | off | on |
| Spacing | change distances between movable objects (exploded views) | off | on |
| Output | render engine and output resolution | off | off |
| Full assembly | any object may move, not only the selection | off | off |

Positions and Spacing are separate on purpose. With Positions on and Spacing off,
the parts may only move together. With Spacing on and Positions off, they may
spread apart but the group keeps its centre.

After Claude's code runs (Preview or Apply), the add-on compares the scene with
how it was before. If anything changed outside the toggles, the whole change is
taken back on the spot and the panel says what was blocked, for example
"Camera is off: changed camera settings of Camera". The proposal stays staged,
so you can allow it or ask Claude for another version. These are always blocked
in both modes: deleting anything, re-parenting, adding constraints, hiding your
objects, changing their materials (use Material mode), and moving objects that
aren't movable. Preserve Geometry still guards meshes, UVs, scale and modifiers.

### Preview

**Preview** runs the staged change on your real scene, records exactly what it
touched, and switches the viewport so you can judge it:

* Material: Solid viewports switch to Material Preview.
* Environment: Material Preview using the scene's own lights and world, so the
  new lighting shows in real time (EEVEE in the viewport, whatever engine you
  render with).
* Composition: the viewport looks through the scene camera.

Your viewport settings come back when the preview ends. While previewing:

* **Original / Proposed** flips the scene between before and after, exactly, so
  you can compare. Nothing is re-run.
* **Changes in this preview** lists the lights created or modified, camera
  changes, world changes, objects moved or rotated, children that follow their
  parent, render settings, and the geometry protection status.

It is not committed:

* **Apply** keeps the proposed change and adds it to History, without running
  the code again (even if you were looking at Original).
* **End Preview** or **Discard** reverts exactly what the preview changed and
  removes the materials it created. End Preview keeps the change staged.
* **Saving while previewing** writes the file without the preview. The add-on
  takes the preview out just before the save and puts it back right after.
* A new Generate result, Undo/Redo or Ctrl+Z ends the preview first.

Because Preview runs Claude's code, it only happens when you press it, and
Preserve Geometry guards it the same way as Apply.

### Undo, Redo and History

Works like a design app's history panel, without going back to Claude:

* **Undo** reverts the newest applied change. Its code and result are kept.
* **Redo** puts the next undone change back exactly as it was. Claude's code is
  not run again, so nothing is duplicated.
* **Go to This Version** (select a row in History) steps back or forward to
  that version; **Original** goes back to before the first change.
* **Apply Again** runs a stored change's code again as a new change, e.g. after
  you applied something else on top, or on an entry from an abandoned branch.
* **Load into Review** puts a stored change back into Review & Apply so you can
  read it, or ask Claude to tweak it.

As in design apps, applying a new change after an Undo ends the redo branch.
Those entries stay in the list (marked with a script icon) and can still be
used with **Apply Again**.

**Only what a change touched is reverted.** Each Apply records before/after
values for exactly the things it changed: material slots and per-face material
assignments, materials and worlds edited in place (a hidden backup copy is
swapped in and out, so node trees come back exactly and keep their names),
object position/rotation/scale/visibility/parenting (exact values, not
rounded), light and camera settings including depth of field, the scene's world,
active camera, colour management, render engine, resolution and EEVEE/Cycles
settings, and objects it created (lights, cameras, backdrops, collections:
hidden on Undo, brought back on Redo). So Undo, Redo, Go to Version and Apply
Again work for whole environment and composition changes too. Other objects, and edits you made by hand afterwards,
are left alone. With Preserve Geometry off, mesh edits are recorded too.

**Blender's own Ctrl+Z still works.** Apply, Undo, Redo and Go To are normal
undo steps, and after any Ctrl+Z / Shift+Ctrl+Z the History re-checks which
changes are in effect. If Ctrl+Z goes back past an Apply, that entry can't be
redone from History any more, but Apply Again still works.

**Clear History** forgets the list and deletes the hidden backups; the scene
stays as it is. History is per session and resets when you open another file.
Hidden backups are named `.c2b~…`. They are left out whenever you save, so your
.blend never contains them.

### Preserve Geometry

When on, every Apply and Preview is checked against a snapshot taken just before
it runs. If the change edits mesh data (vertices, edges, faces) or UV maps,
changes an object's scale,
adds/removes/toggles a modifier, or removes or renames an existing object, the
Apply is rolled back automatically and the proposal stays in the panel so you
can discard it or ask Claude for another version. Moving and rotating objects is
allowed (Composition Match needs it for poses and exploded views), and so are
new materials, lights, cameras and world settings.

Turn it off only when you want Claude to model.

### What stays untouched

* The panel's state (prompt, references, staged change) lives in Blender's
  window manager, which is not saved into `.blend` files. Opening the panel or
  sending a request never modifies your project.
* Only **Apply** commits a change, and only after you press it. **Preview** is
  temporary and is never saved into the file.
* The last request is also written to Blender's config folder as
  `claude2blender/last_request.json` for debugging.

---

## Render Finish (second add-on)

`render_finish/` is a separate, optional add-on. Render a shot once with its passes
(light groups, AO, glossy, depth, Cryptomatte), then relight, grade, add LUTs, glow and
lens effects as **Looks**, and export them without path-tracing again. Install
[`dist/render_finish-0.1.1.zip`](dist/render_finish-0.1.1.zip) the same way as the main
add-on; its panels are in the **Finish** tab. Details: [render_finish/README.md](render_finish/README.md).

## Claude Code skills

`skills/` holds Blender skills for Claude Code: a router (`claude4blender`), a product
studio (`blender-studio`, which also drives Render Finish), a large Blender 5.x craft
library with tested scripts (`blender-craft`), launch films (`saas-animation`), and
notes for Hunyuan3D, UniRig and a render polish loop. Install them into
`~/.claude/skills`:

```
./skills/install_skills.sh --dry-run   # macOS / Linux: preview
./skills/install_skills.sh             # install, skipping existing copies
.\skills\install_skills.ps1           # Windows (PowerShell)
```

Then ask Claude Code for things like "set up a studio light for this product". The
add-on's own Generate requests already carry the most important Blender 5.x notes from
these skills. Sources and licences: [skills/CREDITS.md](skills/CREDITS.md).

## How Generate with Claude works

Blender starts your `claude` CLI on a background thread:

```
claude -p "<prompt + request JSON>" --output-format stream-json --verbose
       --json-schema '{summary, code, message, material, scene}'
       --append-system-prompt "<Blender rules>" --strict-mcp-config
       --tools Read --allowedTools Read --add-dir <reference image folders>
       [--mcp-config <the add-on's read-only helper>] [--model <chosen model>]
```

Follow-ups don't use `--resume`: the conversation so far is kept in the
project's `.c2b` sidecar and sent with each request. Every reply is checked
against the schema before anything is staged.

* **No auto-run.** Claude has only the Read tool, limited to your reference
  image folders. MCP servers are switched off for these runs, so Claude can't
  reach Blender, a shell or the web. Its answer comes back as structured JSON,
  and the code is syntax-checked and staged in Review & Apply. Preserve
  Geometry, History and Undo/Redo apply exactly as before.
* **Images.** Claude opens PNG/JPG/WebP/GIF files itself with the Read tool.
  EXR, HDR, TIFF, TGA and BMP are converted to PNG copies in Blender's config
  folder first (in the add-on's workspace folder). Your
  originals and your .blend are never changed.
* **Workspace.** Runs use their own working folder (`workspace` in the
  add-on's Blender extension folder), so no project files or `CLAUDE.md` get
  mixed in.
* **Finding the CLI.** Blender started from the Dock gets a minimal PATH, so the
  add-on asks your login shell for its PATH and also checks the usual install
  folders. You can set the path yourself in the add-on preferences. The model,
  time limit (default 5 minutes) and API-key handling are set there too.

### Authentication and its limits

Checked against Anthropic's docs on 2026-11-12
(https://code.claude.com/docs/en/iam,
https://code.claude.com/docs/en/legal-and-compliance,
https://code.claude.com/docs/en/agent-sdk/overview):

* **Your own subscription through the official CLI is supported.** `claude -p`
  uses the account you signed in with via `/login` (Pro, Max, Team, Enterprise).
  The add-on never reads, copies, stores or passes tokens; it only starts the
  unmodified `claude` program you installed.
* **`ANTHROPIC_API_KEY` wins in `-p` mode.** The docs say that in
  non-interactive mode the key "is always used when present", which would bill
  your API account. By default the add-on hides that variable from Claude Code
  so your subscription is used. Turn off *Use my Claude subscription sign-in* in
  the preferences if you prefer the API key.
* **Agent SDK: not used.** Anthropic says products built on the Agent SDK must
  use API-key auth, and third-party developers may not offer claude.ai sign-in
  in their products. Using the SDK would therefore mean a separately billed key,
  so v0.3 calls the CLI instead.
* **Everyone uses their own sign-in.** Each person who installs Claude2Blender
  signs in to their own copy of Claude Code (or uses their own API key).
  Nothing is shared or bundled.
* **Usage limits.** Each Generate counts against your plan's normal Claude Code
  limits. Anthropic's limits assume ordinary individual use.

## Claude Desktop fallback (optional)

You don't need this for Generate with Claude. It's for people who already use
the community [Blender MCP](https://github.com/ahujasid/blender-mcp) add-on with
Claude Desktop: press **Copy for Claude Desktop**, paste into Claude Desktop, and
Claude reads the request and stages its change in the same Review & Apply panel.

The Blender MCP has two halves:

```
Claude Desktop ──MCP (stdio)──▶ blender-mcp server (uvx blender-mcp, src/blender_mcp/server.py)
                                     │  JSON over TCP, localhost:9876
                                     ▼
                            MCP for Blender add-on (addon.py) inside Blender
                              • socket thread receives {"type": ..., "params": ...}
                              • queues it; a bpy timer runs it on Blender's main thread
                              • handlers: get_scene_info, get_object_info,
                                get_viewport_screenshot, execute_code, Poly Haven, …
```

Claude2Blender does not open a second socket. It registers a small API object at
`bpy.app.driver_namespace["claude2blender"]`, which Claude reaches with the
MCP's existing `execute_blender_code` tool:

| Call | Purpose |
| --- | --- |
| `get_request()` | The request you last sent: prompt, mode and its guidance, Preserve Geometry rule, selected objects (dimensions, transforms, materials), edit-mode faces per object as compact index ranges, reference image paths, roles and notes, scene units/engine. |
| `live_context()` | The same, built from the current state without pressing Send. |
| `stage_proposal(code, summary)` | Puts Python code in the Review & Apply panel. Syntax is checked immediately. |
| `proposal_status()` | Whether the user applied, discarded or rolled back the change. |
| `expand_indices("0-3,7")` | Turns face strings into lists. |
| `helpers_help()` | Documentation of the `c2b` scene helpers. |
| `scene_layout()` | World-space layout of objects, lights, cameras, world and render settings. |

Staged code runs in Object Mode with `bpy`, `request`, `expand_indices`,
`assign_material` and `c2b` (scene helpers) available. In Environment and
Composition the request includes `permissions` and `scene.layout`.

### Files

```
Claude2Blender/
├── claude2blender/           the add-on (install this)
│   ├── __init__.py           bl_info, registration
│   ├── blender_manifest.toml extension manifest (Blender 5.0+)
│   ├── properties.py         modes, reference roles, panel state
│   ├── claude_cli.py         Generate with Claude: background `claude -p`, status, follow-ups, prefs
│   ├── bridge.py             request building, selection/face capture, API for Claude, MCP status
│   ├── history.py            change history: targeted undo/redo, live preview, Ctrl+Z and save handling
│   ├── materials.py          assign_material (exact object/face targeting), material descriptions
│   ├── scene_tools.py        c2b helpers: lights, camera, backdrop, studio world, parent-safe place/explode/frame
│   ├── guard.py              Allowed Changes: checks what an environment/composition change touched
│   ├── operators.py          send, references, review/apply, history ops, Preserve Geometry guard
│   ├── references.py         thumbnail previews
│   ├── ui.py                 sidebar panels
│   ├── backends.py           Claude Code / Codex CLI adapters
│   ├── result_schema.py      strict reply format checked before anything is staged
│   ├── clipboard.py          paste reference images (PowerShell / osascript+sips / wl-paste)
│   ├── studio.py, companion.py, companion.html, mcp_shim.py   notes, storyboard, localhost companion
│   ├── refmatch.py           measured lighting match
│   ├── presets.py, knowledge.py, quality.py                    material presets and recipes
│   ├── render_queue.py, render_worker.py, render_analysis.py, delivery.py, encode_sequence.py
│   ├── project_state.py      sidecar project state beside the .blend
│   └── models.json, models.py, version.py
├── render_finish/            Render Finish, the optional second add-on
├── skills/                   Claude Code skills (install_skills.sh / .ps1)
├── docs/                     render techniques notes and example renders
├── dist/claude2blender-0.8.3.zip   ready-to-install zip
├── dist/render_finish-0.1.1.zip    ready-to-install zip
├── LICENSE                   GNU GPL v3
├── tests/                    headless tests (no user files opened)
└── build_zip.sh
```

### Tests

```
pip install bpy            # or use Blender itself
python tests/test_headless.py
python tests/test_panels_draw.py
python tests/test_history.py
python tests/test_generate.py            # stand-in CLI; C2B_REAL_CLAUDE=1 adds a real run
python tests/test_materials.py           # faces/objects, preview, saving, images; C2B_REAL_CLAUDE=1 adds
                                         # a real run on a rendered copper photo
python tests/test_clipboard_mac.py       # macOS clipboard paste with osascript/sips faked (no Blender)
python tests/test_scene.py               # v0.5 sample scenes: lighting, camera angle, exploded view,
                                         # refinements, undo/redo, Allowed Changes, Original/Proposed
python tests/test_presets.py             # studio material presets, texture packs, Use Preset
python tests/test_styles.py              # studio styles
python tests/test_refmatch.py            # measured lighting match on a rendered reference
python tests/test_quality.py
python tests/test_backends.py            # Claude Code / Codex adapters with a stand-in CLI
python tests/test_v08.py                 # companion, clipboard, sidecar project, versions
                                         # (C2B_CLIPBOARD=1 adds a real clipboard check, Windows or macOS)
blender -b --factory-startup --python tests/test_studio.py   # needs real Blender: background render queue
blender -b --factory-startup --python tests/test_render_finish.py -- /tmp/rf_out
# The stand-in CLI (tests/fake_cli.py) is a shebang script on macOS/Linux and a
# claude.cmd shim on Windows, so the same tests run on both.
C2B_REAL_CLAUDE=1 python tests/test_scene_real.py   # real Claude on rendered environment and
                                                    # composition references, with follow-ups
                                                    # (renders from the last run: tests/real_results/)
# with Blender:
blender --background --factory-startup --python tests/test_headless.py
```

---

## Known limits

* This is an early version. The automated tests run in headless Blender; a few
  safety features (notably the automatic rollback of a blocked change) have
  been checked there but not yet clicked through in every Blender version.

* Claude doesn't see the viewport during Generate, only the scene description
  and your reference images. It can't compare its result to the photo
  visually; a rendered before/after comparison is the natural next step.
* Material matching is a best estimate from one photo. Lighting in the photo
  affects perceived colour and gloss, and exact patterns need scanned or PBR
  texture maps (the card says when).
* Preview needs the change to be recordable (materials, slots, face assignments,
  transforms, lights, world). If a change can't be reverted from the record, End
  Preview tells you to use Ctrl+Z.
* With the Claude Desktop fallback, Claude sees reference images only if you
  also attach them there.
* The prompt field is single-line (the pencil opens a wider editor).
* Preserve Geometry guards meshes. It does not inspect modifier settings, curves
  or other non-mesh data.
* The undo/redo History resets when Blender restarts or another file is opened.
  The conversation, notes and storyboard are kept in the `.c2b` sidecar of a
  saved file.
* History doesn't record modifier settings, curve edits, compositor nodes or
  deleted objects. A change that deletes objects can only be reverted with
  Ctrl+Z (and Allowed Changes blocks deletion in Environment and Composition).
* Environment and Composition matches are estimates from a single image. Light
  intensities in particular depend on the photo's exposure, so expect to refine
  with a follow-up. Claude doesn't see its own render to self-correct.
* The comparison is Original/Proposed in the live viewport, not a separate
  rendered image side by side. That kept it exact and safe; rendered thumbnails
  are on the roadmap.
* A blocked change is taken back at once from the change record. If it also
  touched something the record can't restore (constraints, deletions), the
  add-on falls back to Blender's own undo after Apply (see the next point).
* The automatic rollback uses Blender's own undo after Apply finishes; it can't run
  in headless tests, so confirm it in the live UI (Ctrl+Z is always the fallback).

## Credits

Created by **Keegan O'Neill**, with **Ben**.

* Keegan O'Neill: **[keegan-oneill.com](https://www.keegan-oneill.com)**
* Ben: **[bentrost.site](https://www.bentrost.site)**

Created with help from the community [Blender MCP](https://github.com/ahujasid/blender-mcp)
project, which is not required to use the add-on. The skills in `skills/` build on
several open-source skill collections; see [skills/CREDITS.md](skills/CREDITS.md) for each
source and its licence.

## License

**Free to use and change.** Claude2Blender is open source under the
[GNU GPL v3](LICENSE) (or later). In plain words: you can use it, share it and
modify it, including for commercial work. If you share a modified version, you
have to share your changes under the same licence too.

Not required, but appreciated: if it helps your work, tag us or link to
[www.keegan-oneill.com](https://www.keegan-oneill.com) and
[www.bentrost.site](https://www.bentrost.site).

## Credits

Claude2Blender is made by:

* **Keegan O'Neill** — [www.keegan-oneill.com](https://www.keegan-oneill.com)
* **Ben Trost** — [www.bentrost.site](https://www.bentrost.site)

## Roadmap

* Render a small before/after comparison next to the reference image, and let
  Claude see it to self-correct (lighting intensity especially).
* HDRI library lookup for environment references that need a real HDRI.
* PBR texture-map sets (albedo/roughness/normal) from a scan folder.
