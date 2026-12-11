# What was rejected, why, and what to do instead

## Image

| Rejected | Why it failed | Instead |
|---|---|---|
| Shallow depth of field ("way too severe", "blurry as hell") | The viewer cannot read the product | Measure blur, f/8 and up: [camera/depth-of-field.md](../camera/depth-of-field.md) |
| Fog, bloom veil and colour fringing on stills | Reads as blur and haze, and renders slowly | `grade` preset "still", no world volume |
| Hero "too bright, a bit less brightness and more clarity" | Highlights washed the form out | Exposure -0.35, bloom off |
| Shots where the product barely receives light | A dark product on dark reads as nothing | Key or rim must hit the product |
| Lamp reflections in the floor | Shows where the lights are | `lights.keep_off` |
| Circular halo or visible vignette on a plain wall | Looks like a filter | Vignette shaped to the frame, very soft |
| Lighting that steps visibly between shots | Looks like an error | Keep lamps stable across a transition |
| Hard cube edges on set blocks | "Cartoon" lines | Round bevels, flat faces |
| Random cables and wires | Clutter that was not asked for | Add nothing the shot does not need |
| Plinth units facing unrelated directions; floating blocks | Composition looks accidental | Same facing logic; blocks stand on the ground and run off frame |

## Materials and models

| Rejected | Why | Instead |
|---|---|---|
| Yellow or brass disc under the knob | Wrong material: it is clear resin | Lightly frosted clear |
| Black patches on the front logo | Front logo is embossed, same plastic as shell | Only the rear logo is black |
| Top shell too rough; per-face finishes on CAD meshes ("broken geometry") | Sawtooth facets and speckle | Blend inside one material by position |
| Rebuilt solid box; bends and gaps ("piss poor"); new model instead of a nudge | It stopped looking like a folded box, and it replaced their work | Keep their dieline mesh, fix only the defect |
| Wavy normal-map lines or dyed flecks on the printed consumer box | Printed board is smooth | Flat printed material |
| Dull grey institutional board | Does not read as chipboard | Warm tan with fibre specks |
| Obvious board texture | Fights the print | Small and quiet |

## Text on boards

| Rejected | Why | Instead |
|---|---|---|
| Wordy or detailed callouts ("under the fingers", spec numbers) | "keep them simpler" | A short label per part. Key features carries size, weight and USB; the interaction board shows how you use it, with arrows |

## Motion and sound

| Rejected | Why | Instead |
|---|---|---|
| Abrupt whips ("remove the abrupt whip at 1422") | Jerks the eye | `anim.remove_whip`: a slow push |
| Colour copies popping or ghosting in | Reads as a glitch | Fade in gradually, white original stays primary |
| Knob rotating while steering a 2D screen | Not how it is used | Translate only |
| Repetitive sections | Loses attention | Cut them |
| Fade to black to remove the box | Cheap transition | Box slides out of frame in low light |
| Size or position jumps, spin hitches between shots | Breaks the single-take feeling | `anim.check_motion`, then watch it |
| Synthesised whooshes and clicks ("gamey") | Sounds like a game UI | Real recorded foley, quiet |
| Sound on knob movement | The real knob is silent | No sound |
| Logo boom at the end | Cliché | Let the music finish |

## Way of working

| Frustration | Rule |
|---|---|
| "do not reduce the samples did i tell you to do that?" | Never change quality settings unasked |
| "this should not take rucking hours" | Time one frame, say the total, offer the speed preset |
| Rebuilding their model | Adjust "very slightly" |
| Repeated failed attempts at one fix | After two misses, show what you see and ask |
| Finals before approval | "send me samples before actual renders" |
| Guessing | "ask me if you are confused" |
