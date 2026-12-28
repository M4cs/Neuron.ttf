# Reproducing the private photo study

Use the saved training volume to verify the results. The repository contains reviewed text source and test logic. The image corpora, landmarks, third-party encoder files, picks, manifests with per-photo identifiers, learned outputs, exact tapes and credits stay in the private store.

## Quick verification

Use PowerShell 7 in this directory. CPU scripts use the existing Python environment with NumPy, SciPy, Pillow, uharfbuzz, fontTools, threadpoolctl and the browser test dependencies. Node needs the existing compiler dependencies. Activate the project package paths first. The photo scripts share the relative layout of the latent compiler and the sibling research directories.

```powershell
& ./PhotoStorage.ps1 -PlannedGiB 1
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
python -B harbor_verify.py
python -B rebuild.py lumen/solis lumen/harbor
python -B rebuild_tiers.py
python -B one_board.py
Push-Location ../varprism
python -B patchverify.py
python -B harborseal.py --deep
Pop-Location
```

The historical tier receipt in `layers/harbor/harbor-proof.json` pins the original compiler with its `family` directory. The private branch names that directory `engine`. Use `rebuild_tiers.py` in this checkout. It verifies the original receipt, all 81 file digests, the source after reversing those two files’ import paths, and both helper modules. It recompiles 96 × 64 and 384 × 256 in new folders on the study volume and checks the exact font and model summary hashes. The original `harbortierseal.py` remains frozen for use in the original directory layout.

`one_board.py` reads the verified RGB samples for Dog 13 and Cat 18 and writes the two labeled pairs to `camera/comparisons/heldmode/one-symbol.png`. It checks that exactly one of the 12,303 characters differs within each pair.

The read-only verifier checks the local evidence against these 192 × 128 final program hashes.

| Program | SHA-256 |
|---|---|
| Solis | 8981b70dd18f4b0768fe812a31fbbb789e87859a443dc68f60aa8f35c6629478 |
| Harbor | 674a652ccf9e766bdfe66b0328d7ed2bf2133d007e337fc07d35c92da6fb78b6 |

For interactive checks open `camera/harbor.html`, `camera/compare.html`, `camera/lumen/harbor/plain/index.html` or `layers/harbor/tiers/index.html`. The integrated page requires the local directory tree. The single-file demo `camera/downloads/Harbor-One-Character.html` requires only a compatible browser. The 192 editor and its CSS proof are in `camera/downloads/Neuron-Harbor-local.zip`. Preserve the three included notices. The earlier Solis kit and browser checks stay independent.

## Controlled reruns

Use a clean experiment directory for training and a separate private checkout for file generation if changing settings. Several scripts intentionally reject frozen targets. The paths below describe the recorded pipeline. Do not regenerate or relabel a held split in place. Some older verification harnesses pin their original file locations on E. Run them against the sealed originals. Refit outputs can differ with GPU kernels and library versions. Byte-level parity here refers to compiling an unchanged fitted program.

GPU commands below use the existing local Python 3.11 CUDA environment with PyTorch, NumPy, Pillow, OpenCV and transformers. Set `$env:NEURON_PHOTO_PROFILE = 'lumen'`, `$env:HF_HUB_OFFLINE = '1'` and `$env:TRANSFORMERS_OFFLINE = '1'` during the GPU stage. Use the pinned local SigLIP 2 snapshot. Only the GPU-side fit and scoring programs need it. Set the correct module path for the selected interpreter. The CPU reference does not need PyTorch.

### Inputs, photo training and independent samples

Use [the catalog filter](../varwild/catalog.py), [the photo intake](../varwild/gather.py), [Vista](../varvista/README.md), [the paired follow-up](../varvista/FOCUS.md) and the Lumen components in [README.md](README.md). Confirm the 56k base teacher, the separate 12k focus1 and control1 results, the magnifier, and the shared palette, patch decoder and masked sampler. Training and test-group evidence lives in `vista/provenance.json`, `vista/refine/*/provenance.json`, `camera/lumen/held` and `portrait/pool`.

The base response bank `camera/lumen/ambient56` comes from the commands below.

```powershell
python -B candidates.py c56 teacher.pt --n 32 --count 192 --steps 36 --seed 9137302 --cfg 2.1 2.6 3.2 3.8
python -B pairbank.py co56 teacher.pt
python -B pairbank.py merge c56 co56 chosen56
python -B neighborhood.py chosen56 ambient56 --copies 16 --rho 0.993
```

For the portrait study, CPU `pose.py` creates the sorted training-only grid and the roster digest. Eye coordinates are private manual annotations from that roster in `portrait/cat.txt` and `portrait/dog.txt`. CPU `faces.py study` normalizes the 223 candidates. Use the original 194 accepted entries. Pupil1 was an early pilot with a different parent. Pupil2 and pupil3 use the same ordered 12,000 batches. The --position value scales the new fields' learning rate.

```powershell
python -B portrait.py study pupil1
python -B portrait.py study pupil2 --teacher control1 --steps 12000 --every 2000 --lr 0.000155 --aug 0.72 --coarse 0.45
python -B portrait.py study pupil3 --teacher control1 --steps 12000 --every 2000 --lr 0.000155 --aug 0.72 --coarse 0.45 --position 24
python -B portrait_test.py paired-replay refine/control1 pupil1/ema-04200.pt pupil2/ema-04000.pt pupil3/ema-04000.pt --fresh
```

The 64 Gaussian seeds in fresh_panel.py are shared across the two labels. The replay matched all four original arrays and scores in `portrait/paired-fresh`. The labels alone and Gaussian noise enter sampling. The screening model scores the result afterwards. No subject is selected by reference similarity at test time.

### Conditional student

Run GPU bank.py, CPU rank.py and group_screen.py, then GPU upgrade.py. Build the calibrated pet-screen inputs in [PETS.md](../varprism/PETS.md) before the group screen. The Solis and Harbor training banks use exactly the same non-pet response groups. The extra pairing uses the precomputed training proposals only.

```powershell
python -B bank.py road1 vista/refine/control1/teacher.pt car bird butterfly
python -B bank.py p3t4000 portrait/pupil3/ema-04000.pt cat dog --seed 1767014 --count 512 --cfg 1.85 2.25 2.7 3.2
python -B rank.py road1
python -B group_screen.py p3t4000 bs3b
python -B duets.py bs3b duet
python -B upgrade.py road1 road1set --rho 0.993
python -B upgrade.py bs3b bs3draws --rho 0.995
python -B upgrade.py bs3b bs3split --rho 0.995 --sibling 0.91
python -B upgrade.py duet duetdraw --rho 0.995
python -B upgrade.py combine ambient56 ambient57 road1set bs3draws
python -B upgrade.py combine ambient56 ambient58 road1set bs3split
python -B upgrade.py combine ambient56 ambient59 road1set duetdraw
```

The following recipe uses ambient59. Use ambient57, solis and Solis for the baseline, or ambient58, parallax and Parallax for the narrower alternative. The unsuffixed program inherits the temperature 0.68 and guidance 1.25 from develop_vista.py.

```powershell
python -B vista.py ambient59 duality-raw --k 2 --edition DualityRaw
python -B directions.py ambient59 duality-raw
python -B develop_vista.py duality-raw duality Duality --scale 8.5
python -B wingfit.py ambient59 duality kin Kin
python -B wingfit.py ambient59 duality kinship Kinship --align
python -B wingfit.py ambient59 duality harbor Harbor --align --halo
$d = Join-Path $env:NEURON_STORE 'camera/lumen/harbor'
node --max-old-space-size=5400 ../latent/build.mjs $d $d --layers --pair --trace
```

Repeat the Node invocation for the other needed program directories. The five variant programs are controls, not public versions. The compiler recognizes the optional conditional rows. Programs without those rows retain their old path.

### Measurements

Check `camera/comparisons/solis-vista`, `camera/comparisons/harbor-solis` and `camera/comparisons/heldmode`. The holding experiment uses seeds 0–127 in an exact 32 × 4 arrangement. The separate random test uses independent upper bits, preserving only the first symbol. CPU steps below operate on the actual TTFs.

```powershell
python -B retain.py vista solis solis-vista
python -B retain.py solis harbor harbor-solis
foreach ($edition in 'solis','parallax','duality','kin','kinship','harbor') {
    python -B siblings.py $edition heldmode
}
python -B independent_pairs.py
python -B onechange.py
```

Use GPU-mode Python with the lumen profile for the lab diagnostics below.

```powershell
python -B native_screen.py harbor-solis
python -B proximity.py harbor-solis
python -B sibling_view.py heldmode solis harbor
```

These expose the limited amount of new variation remaining after a coarse composition is selected. The unscreened teacher panel and the selected compiled distribution are separate experiments. The latter shares the curation model with the evaluator. See [HARBOR.md](HARBOR.md) for interpretation, caveats and the local borrowing checks.

### Native pages and proof

CPU viewer.py checks aliases and cue combinations. For this study `picks.json` and `choices.json` contain the same prompt and seed list in both models. The commands assume fresh outputs or the existing unchanged selections. See [Harbor projection commands](../varprism/HARBOR-TIERS.md) and [browser proof](../varoptic/vistaproof/README.md). Run the projection commands and the Harbor packaging steps in the header of `../varoptic/vistaproof/harbor.py` before the integrated page. The tier harness command is `python -B layers.py harbor --cards 0 1 2 3 4 5 --paired --browser both --mode full` in that directory. Browser tests need the local QA modules and installed Chrome and Firefox. Set TEMP and TMP on the data drive before launching them. Keep whichever SDK and package paths your local QA environment already uses.

```powershell
python -B viewer.py lumen/harbor
python -B pick.py lumen/harbor
python -B verify_editor.py lumen/harbor
python -B compare_fonts.py
python -B paircheck.py chrome all
python -B paircheck.py firefox all
python -B harbor_page.py
python -B harbor_check.py chrome
python -B harbor_check.py firefox
```

The final two scripts exercise all four one-character controls, check the unchanged raw text, and load an isolated copy of the standalone document. The landing page uses a local file URL for the tier study so the link works through the Windows junction. Only the standalone file and complete detached ZIP have no dependencies on the output tree.
