# Varfish

Original fox-fishing foregrounds drawn at 192×128 with the Unified palette and clear label 16. Uses only NumPy, Pillow and Python. No external assets. This source generator runs offline. It is not used by a font or browser.

Run `python -B freeze.py` to verify the frozen split and `python -B review.py` to reproduce the small preview and contact checks. The latter uses sibling varworld for backgrounds only. The 12 training rows cover every permitted fox and prop pair once. Four additional examples exercise the independent held fox and prop designs. No exhaustive pose sweep was run. Canal fishing is reserved at every light. The two other negative checks exercise a held pose and a held pair.

From the parent directory, use `q=varfish.controls(dict(setting='pine lake',color='blue',light='dawn'),0,'fern','jetty')` then `indices,parts,anchors=varfish.render_train(q)`. The generic `render` supports held-out evaluation. Part IDs describe the visible indexed raster. Coordinates in `anchors` use 96×64 units. The actual paw, tip and float contacts are the natural semantic anchors. For compatibility with the existing regressor frontAxle and rearAxle reuse the rod tip and float. Recommended profile is left at cx 61 and floor 46. The companion foreground deck joins the world pier at this location. Varworld supplies a pier for all fishing scenes, including a skiff moored beside it.

