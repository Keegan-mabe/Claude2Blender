# Vertical cut from a 16:9 film

A centre crop fails. Recompose per shot.

1. Keyframe `(frame, scale, source centre x, top)` with smoothstep between keys: tight on features, pulled back for groups.
2. Fill above and below by extending the background (black on black stages).
3. Burned-in landscape labels: remove them (matte over the flat background and fill), then add new labels laid out for vertical. Easier: render callouts onto clean frames separately for each format, so keep the clean frames.
4. Gentle scrims behind text.
5. Resample with Lanczos, encode x264 CRF 16, BT.709. Reuse the same audio.
6. Check a contact sheet of every section, then watch.

Working example: `film/axiom_launch/post/vertical/` (`framing.py`, `labels.py`, `matte.py`, `build.py`).
