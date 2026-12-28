# Solis · Native Prism readouts

This local experiment uses the frozen token readouts from Prism and the new Solis inference tables. The original Solis font SHA-256 is `8981b70dd18f4b0768fe812a31fbbb789e87859a443dc68f60aa8f35c6629478`. Solis has the original 12,288-token dictionary and 4,095-color Lumen palette. Their hashes and metadata match exactly. The stored 96 and 384 readouts can therefore be reused byte for byte. The applied 96 table was fitted on every one of 7,389 original training frames. The applied 384 table used the 5,407 eligible full-size training pairs as described in README.md. No additional alignment data entered either fit.

Generated outputs live under `E:/Glyphs/Neuron-Research/layers/solis`. The three named subfolders small, large and native-picks carry exact copies of the updated acknowledgements from camera/lumen/solis. Keep COMMONS-CREDITS.txt (1,373,734 bytes), TF-FLOWERS-CREDITS.txt and LICENSE-Metadata.txt with the derivatives. Older Vista proofs, dictionaries and source weights remain unchanged.

All three native fonts have identical GSUB, GPOS, GDEF, cmap, fvar and CPAL tables. For the first six entries of Solis cards.json, all 17 PLAY positions matched the CPU reference. The other 13 were checked at PLAY 1, 8 and 16. HarfBuzz 15.0.0 produced identical glyph IDs and coordinates across all three tiers. The numerical reference and actual colored glyph contours agreed across 866,304 shared token positions and 18,192,384 color indices. This checks 423 shaping runs. Browser testing belongs to the separate script-free proof.

Use the sources in include-solis.txt alongside the baseline include.txt and the original local training artifacts. In a fresh run, complete the baseline readout steps from README.md first. The following commands read the source model and write new Solis tier folders. They refuse to replace existing tier folders.

```powershell
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
python -B solis.py
python -B solisproof.py
node solisboards.mjs
python -B solisseal.py
```

To verify an existing build run only solisseal.py. The seal excludes the browser team's adjacent tier proofs. The comparison and detail sheets reconstruct the terminal state from native HarfBuzz output and actual font geometry. Higher resolution changes the tile rendering of the same sampled field. Prior training calibration comparisons in README.md quantify the remaining gap to bicubic enlargement.
