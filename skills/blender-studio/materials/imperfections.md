# Realism and micro imperfections

## Size rule, before adding anything
pixels = feature size (mm) x pixels per mm in that shot. Under about 2 px it vanishes or turns to noise.

| Layer | Size | Shows in |
|---|---|---|
| Moulded grain | 0.05-0.15 mm real; about 0.2 mm to survive a hero frame | macros, hero |
| Roughness mottling | 5-40 mm | every shot, in reflections |
| Edge highlight (bevel) | 0.2-0.6 mm | most shots |
| Part gaps, parting lines | 0.1-0.4 mm | medium, close |
| Prints, smudges | 10-20 mm | grazing reflections |
| Dust, fibres | 0.05-2 mm | close, sparingly |

## Recipe the user picked (then asked a bit bigger)
- Roughness swing about 0.16 at 13 mm plus 0.07 at 3 mm; shell broad swing cut to about 0.09.
- Grain noise scale about 3500-3900 (wrist rest and feet about 2900), strength about 0.4, on **every** exterior material so no part looks different.
- Under hard light, strong mottling reads as blotches on dark gloss: drop broad swing to 0.04-0.06.
- Keep roughness nearly even between raised dots, or it reads as dents.

## Rules
- Imperfection lives mostly in roughness. Scratch or print photos: Non-Color, remapped into a narrow band around the base value.
- Three levels, agreed with the user: **factory** (default for a launch), **handled** (faint prints, a few specks), **used**.
- Never damage the product in a way that suggests poor quality. Do not invent a parting line across a visible face.
- Moving parts: masks from **object** coordinates, or the texture swims.
- Procedural ring "fingerprints" look like moiré; use a real map or nothing.
- Show an A/B/C strip of the same crop and let them pick.
- After any texture change, check 100% crops of every part.
