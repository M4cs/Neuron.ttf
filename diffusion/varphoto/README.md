# Photographic diffusion in OpenType

For the live **Harbor 85** font, start with [training, compilation and verification](WIDE-TRAINING.md).

For the earlier studies, see the [Harbor and Solis measurements](HARBOR.md) and [local reproduction guide](REPLAY.md). The local study adds a one-character intervention, a second pet composition per mode, and matching 96, 192 and 384 readouts. Earlier results below remain historical baselines.

Local research on ordinary TrueType outlines, GSUB, GPOS, COLR/CPAL and a PLAY axis. Runtime input is one unbroken string. No images, network model, WebGPU, canvas or server participate in font rendering. The editor chooses text and steps, prepares seeded noise and displays a diagnostic lexicon.

## Boundaries

The full teacher is an offline RGB diffusion U-Net. Its learned filters do not run inside the font. The native student has its own learned global scene distributions, a two-pass masked graph for six overlapping region variables, and a learned discrete masked model for 6,144 visual tokens. At a site, the table receives the spatial condition and a three-state summary for each cardinal neighbor. Reveal time and draw quantile come from the noise tape. The lookup emits one of 12,288 codes. A learned dictionary maps each code to a 2×2 block of palette indices and the font draws them. Each site is committed once during 16 rounds.

Training responses are generated from independently perturbed Gaussian inputs to the offline teacher. Local soft clusters predict spatial conditioning fields. Training may preselect clearer, diverse modes using a frozen SigLIP 2 model. Text cues tilt a finite distribution over these modes. Some nouns can instead provide a setting when another subject comes first. The spelling aliases, spatial supports, eligibility list and parser are authored. The first noise character has a large effect on composition. Extra local entropy does not imply new underlying geometry. No per-image reference pixel, external model router, caption hash or source file is passed to the font at runtime.

## Local inputs and provenance

Use the dedicated research volume selected by NEURON_STORE. The working example uses E:/Glyphs/Neuron-Research. Keep outputs, CUDA caches and temporary browser profiles on that volume. Do not commit any source photos, credits with per-photo metadata, private fit assets, generated image sheets, externally trained weights, or derived fonts. Preserve each release candidate with its TF-FLOWERS-CREDITS.txt, COMMONS-CREDITS.txt and LICENSE-Metadata.txt. Public redistribution is outside this experiment.

The sibling varwild source checks the PD12M catalog revision and metadata, verifies download digests, restricts records to Commons JPEGs marked CC0, rejects metadata conflicts, screens for recognizable subjects and performs train/evaluation grouping. The designation is from the source catalog. Author metadata is incomplete. The TF Flowers split in data.py keeps known owner groups together. The supplemental cohort keeps all original test IDs and pixel hashes fixed. An auxiliary framing experiment scores only training thumbnails. All 1,212 photos in the original two held splits remain out of model fitting. They have been used for repeated evaluation and are not a new blind test.

Training uses a trusted local Python 3.11 environment with PyTorch, NumPy, Pillow and OpenCV. Text screening also uses transformers and pre-existing pinned SigLIP 2 weights offline. Native checks use a CPU environment with NumPy, scipy, Pillow, fontTools, uharfbuzz and Playwright. Use Node for the compiler. See the source manifests and README files in varvista, varpetals, varwild, varoptic, varink, varmacro and varlenscheck. All shell fragments assume an already prepared research tree, a developer PowerShell and the correct dependencies for the named phase. Do not restart a training job until the current logs and receipts have been checked.

## Reconstruction and generation

The codec benchmark has a local input photograph. For generation that image is absent. The Lens branch uses a 255-color palette, five flowers, a 96×64 lattice and optional native 96×64, 192×128 and 384×256 decoders. Lumen uses the larger common patch alphabet with 4,095 visible colors plus a mask color, a vocabulary of 19 families and optional secondary controls. Keep the earlier Lens outputs unchanged.

For Lumen set NEURON_PHOTO_PROFILE to lumen during GPU work. `stock.py`, `encode.py`, `score.py` and `export.py proof` create the local sampler in order. The original residual detail network in `camera/magnify` came from `detailer.py` with no profile and train-only Flowers. Training this module is independent of student generation. `studio.py` and `vista.py` read these outputs and a particular set of sampled teacher neighborhoods. The 10k checkpoint proof used `vista.py explore10 look --checkpoint ema-010000.pt --edition Vista10`. The 25k development study uses the following steps from this directory. Do not overwrite any frozen program.

```powershell
python -B candidates.py c25 ema-025000.pt --n 8 --count 40 --steps 28
python -B neighborhood.py c25 ambient25 --copies 16 --rho 0.992
python -B vista.py ambient25 twilight --k 2 --edition Twilight
python -B directions.py ambient25 twilight
$d = Join-Path $env:NEURON_STORE 'camera/lumen/twilight'
node --max-old-space-size=5400 ../latent/build.mjs $d $d --layers --pair --trace
```

Keep noise IDs, direction decisions, local digests and times alongside each fit. The guarded candidate pools are for training. `screen_protocol.py` freezes new held Gaussian seeds before the follow-up fits, and `holdout.py` uses every seed at fixed scale without filtering. The screening encoder is also used in curation, so its agreement is only a proxy. See the original unfiltered panels as well.

## Native checks

Use CPU Python here without NEURON_PHOTO_PROFILE. The reference uses only the compiled prior, transition table, decoder, phrase and tape. The script-free proof and browser checks live under ../varoptic/vistaproof.

```powershell
python -B viewer.py lumen/twilight
python -B pick.py lumen/twilight
python -B verify_editor.py lumen/twilight
```

Inspect the output, keep the offline standalone page near the script-free proof, and use the actual supported prompts. The full trace test includes 17 playback levels. Production browsers may fail or take longer if the font is large or a text engine breaks up the run. The no-script proof tests the browser renderer independently of the JS editor.
