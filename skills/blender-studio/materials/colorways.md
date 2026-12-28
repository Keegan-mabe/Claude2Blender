# Colour variants

Same camera, same light, same framing. Only the shell colour changes.

- Only the brand's real colours. Convert hex with `materials.lin`.
- `product.recolor(root, "ShellMaterialName", "#3080E0", "blue")` makes a material copy and links it per object, so the white original stays white.
- Make sure logos and accents keep their own materials; count recoloured slots in the log.
- Accent option: if the user asks, offer the marigold shell with a charcoal accent line.
- Dark colours: rims x1.6, exposure +0.25, then compare brightness with the white version.
- White original is the primary in any group.

## Batch
`tools/colorway_batch.py` with a small JSON job (format in the file). Run with `CHECK=1` first, make a contact sheet, then run for real. It skips finished files.
