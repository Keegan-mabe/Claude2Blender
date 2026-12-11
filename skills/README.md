# Claude4Blender skills

Skills Claude uses when it works with Blender, sorted into buckets and used only when needed. Open `claude4blender/SKILL.md` first: it is the router and lists the order of use.

| Order | Skill | Bucket | What it is |
|---|---|---|---|
| 1 | [`saas-animation`](saas-animation/SKILL.md) | film | ads and launch films: storyboard, approval gate, build, render, sound (existing, reconciled with the rest) |
| 2 | [`hunyuan3d`](hunyuan3d/SKILL.md) | generators | Hunyuan3D 2.0 and 2.1 together: image to 3D for props and set dressing, with licence and hardware checks |
| 3 | [`unirig`](unirig/SKILL.md) | none (standalone) | automatic skeleton and skin weights for organic or articulated meshes |
| 4 | [`blender-studio`](blender-studio/SKILL.md) | product | the user's product studio: approved taste, render settings, sets, stills, films, and Render Finish for Looks without re-rendering. Wins over craft for product work |
| 4 | [`blender-craft`](blender-craft/SKILL.md) | craft | the merged Blender bucket: 3 skill repos combined, 53 references, tested scripts for Blender 5.x |
| 5 | [`dream-loop`](dream-loop/SKILL.md) | standalone, **last** | optional target-and-critic polish loop on a render that already works |

Every bucket's `SKILL.md` is short and routes to `references/` files that load only when the task needs them, so adding skills does not bloat the context.

## Files here
- `MERGE_LOG.md`: every merge, drop and contradiction, and how it was settled. Read it before changing a rule.
- `CREDITS.md`: sources and licences.
- `install_skills.ps1` / `install_skills.sh`: copy the skills into `~/.claude/skills` (and `~/.agents/skills` for Codex). `-DryRun` first.

## Using them
- **In a Claude Code session** (the way this project is built): install them (below), then just ask: "make a launch film", "turn this photo into a 3D prop", "rig this creature", "set up a studio light for this
  product". Claude reads the router and opens only what applies. Without installing, point Claude at this folder.
- **Inside Blender, from the Claude2Blender panel**: the add-on's prompt now carries the most important Blender 5.x rules and lighting values from these skills. The skills themselves are not loaded there (the
  add-on gives Claude a read-only view of your reference images and scene).
- **Scripts** run headless: `blender -b file.blend --python blender-craft/scripts/<script>.py -- <flags>`; each script's top comment lists its flags and it prints one JSON line.

```
.\install_skills.ps1 -DryRun       # preview
.\install_skills.ps1               # install, skipping existing copies
```

On macOS or Linux (Terminal):

```
./skills/install_skills.sh --dry-run   # preview
./skills/install_skills.sh             # install into ~/.claude/skills, skipping existing copies
```
