# Framing

- Product centred, completely in frame, with margin. Fill about 0.6-0.8.
- Set the resolution first, then `camera.fit(cam, product.meshes(root), fill)`. It uses real vertices; bounding boxes of rotated or open parts frame far too loose.
- Fill values that worked: straight front 0.62, top plan 0.72, side 0.80, LED and underside 0.70.
- Front, side, plan views: truly square to the axis, level horizon.
- Text shots: leave one side clear before animating, and never let text cover the product.
- Exploded views: keep every part with a visible callout inside the frame.
- New aspect of an approved shot: `camera.recrop(cam, old_size, new_size)` keeps horizontal field of view and product size.
- Editorial pairs: two units at different depths or heights, relating to each other.
- 3/4 view at slight elevation reads the silhouette best for a hero.
