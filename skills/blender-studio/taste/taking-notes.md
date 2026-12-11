# Reading the user's notes

Notes are short, fast and typed in a hurry. Restate one line back as: **where** (shot, area), **what is wrong**, **what is wanted**, **what stays**. Then change only that.

| They say | Usually means | First move |
|---|---|---|
| "blurry" | Depth of field too shallow, or bloom, fringing, fog, denoise | Check all four, not just focus |
| "too bright" | Lacking clarity | Exposure down about 0.35, bloom off |
| "dull" | Colour drifted grey or less saturated | Compare base colour with the reference |
| "broken geometry" | Shading artefacts: per-face materials, coincident faces, bad normals | 100% crop of the area |
| "just slightly" | One small change, same construction | Do not rebuild |
| "make the whole thing square" | Restore the original asset shape | Reload the downloaded mesh |
| "abrupt", "jumps" | A speed or direction break | `anim.check_motion`, then watch |
| A frame number | Fix that moment, keep the rest | Test render that frame and neighbours |
| An image attached with "this exact same shot" | Same camera, light, size of product | Change only what is named |

Ambiguous ratios or counts: say how you read it ("I read 9 by 4 by 5 as 4:5") and carry on if cheap, ask if the render is long.

## Prompt shape that works

If a request is vague and big, offer this and fill what you can yourself:

```
PRODUCT:      model file, current version
GOAL:         who sees it, what they should take away
FORMAT:       length, aspect, resolution, deadline
REFERENCES:   link - take ONLY <what> from it
MUST SHOW:
MUST NOT:
REAL MATERIALS:
LOCKED:       must not change
AUTONOMY:     decide yourself / ask before
DONE WHEN:
```

And for notes: `SEE / WANT / KEEP`.

## Record it

Approval or rejection that will matter again → one line with the reason in [approved.md](approved.md) or [rejected.md](rejected.md).
