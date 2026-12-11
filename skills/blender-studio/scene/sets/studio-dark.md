# Dark studio

`lights.dark_studio()`: dark satin sweep and four lamps, measured from the approved file.

| Lamp | Size (m) | Watts | Job |
|---|---|---|---|
| Key softbox, high front-left | 1.7 x 1.7 | 220 | shape, warm-neutral |
| Rim strip back-left | 0.05 x 0.9 | 45 | edge line |
| Rim strip back-right | 0.05 x 0.9 | 38 | edge line |
| Warm bounce low front | 1.0 x 0.25 | 6 | lifts the shadow side |

- World nearly black (0.0025). Exposure -3.5 film, -3.85 stills. These watts assume that exposure.
- The close hero keeps the soft rim streak on the floor. In **wide** shots the streaks give away the lamps: `lights.dark_studio(rim_on_floor=False)`.
- No fog volume on stills. It was in the early film scene; it made stills hazy, slow, and cutouts opaque.
- Dark colour variants: rims x1.6, +0.25 EV.
- Transparent cutouts: `film_transparent`, hide the sweep and every non-product object, compositor off, RGBA.
