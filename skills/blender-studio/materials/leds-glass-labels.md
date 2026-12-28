# LEDs, clear parts, logos, labels

## LED ring
`materials.led_ring(name, centre, radius, parent=...)`: emissive torus (strength 40) plus a 0.4 W point spill so shell and desk pick up the glow.
- Use the real colour (AXIOM: green).
- Parent it to the part it belongs to, so it travels in the exploded view. Copy that part's hide keys.
- Colour copies made before the ring was added will not have it: add the ring, then duplicate.
- Glow shots: dim the rig instead of cranking the LED.

## Clear parts
- Light diffuser: slightly frosted clear resin, roughness about 0.24, IOR 1.49, near-white. Never brass or yellow.
- Needs thickness and transmission bounces.
- A diffuser lit from the side: frost the back face, keep the front polished.

## Logos and printed labels
- Always the real art file.
- Check each logo's real process: embossed in the same plastic (no colour change) vs infilled or printed.
- Underside label: small, medium-light grey, densely set like a real regulatory print. Never invent certification marks or claims; use only what the user gives.
- On-screen type: IBM Plex Sans.
