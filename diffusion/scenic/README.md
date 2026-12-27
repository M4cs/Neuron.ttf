# Scenic training distributions

These 48 original, parameterized settings add 581 terms to the scene vocabulary. The drawing routines create discrete observations during training. The font receives learned weights and a color bank. It never needs these routines or any contact sheet at inference time.

## Files and API

`fields.py` and `settings.json` provide the training interface. They use NumPy and Pillow. The Python module exports `extra`, an ordered list of scene IDs, and `settings`, the matching metadata. Keep the published order when extending the preceding 48 Atlas scene IDs.

- `landscape(scene, seed)` returns a `uint8` array shaped `(108, 192)` with class labels 0 through 8. Coordinates are consistent across examples. Random draws perturb details such as ridge heights, cloud shapes, water, foreground texture and window lights.
- `sample(scene, seed, w=72, h=48, rng=None)` returns a `uint8` array shaped `(h, w)` with color labels 0 through 7. It applies the same 3 × 3 vote and light threshold as Atlas. If supplied, `rng` is a NumPy generator shared across a scene’s examples.
- Each `aliases` array begins with its canonical ID and contains unique, lowercase ASCII phrases. Some aliases previously identified a broader scene. The more specific new terms should replace old scene entries. Keep unrelated object and lighting words intact.
- Each `palette` contains eight space-separated, lowercase RGB hex values in ink order. The first four describe the darkest key through the vivid accent. The next three shade the sky. The last ink is the highlight.

The sky setting controls visible openings marked 0. `default` uses the normal three bands and sun. `none` keeps the bands and omits the automatic sun. These scenes often draw a local light source. `stars` starts in ink 4, with sparse points in ink 7. `flat` is constant ink 6.

## Diagnostics

Use Python with NumPy and Pillow in this directory.

```powershell
python proof.py --count 120 --prefix all
python proof.py --count 120 --size 96 --prefix all
python audit.py --reports
python proof.py highway --count 120 --prefix drive
```

`proof.py` writes a contact sheet and metrics under `check/`. For a single scene, it also writes a close-up. The preview approximates the pre-training signal using the same blend of modal label and mean as the projection fit. Percentages report mean per-pixel agreement with the modal label, averaged over seeds. These percentages measure alignment of authored examples. Evaluate compiled-model accuracy separately with actual shaped text.

For the driving layout, the highway road starts at y = 89 of 108, with broken markings at y = 98. The sun is near x = 151 and y = 17, above the typical driver. Additional tests check road coverage, the bright line, sun visibility and contrast outside a large central occlusion.

To check alias collisions against a particular earlier vocabulary, supply its path.

```powershell
python audit.py --base ../expanded/out/vocab.json
```

With the expanded 72 × 48 vocabulary, 93 prior scene aliases become more precise. All old scene labels retain at least one term. None of these aliases overwrite an object or light. Across both resolutions, the audit covers 11,520 training observations.
