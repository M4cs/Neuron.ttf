# Neuron.ttf latent research

The [research guide](../../RESEARCH.md) records the goals and experiment order. For the released Trail font, see the [rebuild instructions](../../README.md#current-models) and [verified proof](../varplain/trailproof/README.md). This directory also contains experimental checkpoints. Start with **Unified** for the first shared two-domain student, **Overland** for the interaction control and **Sky V** for the two-level experiment.

[Joint browser proof](detail/unified-panel.png) · [Overland](detail/overland-panel.png) · [Sky](../../research/sky.png) · [Frozen prompt set](../../research/unification-v1.json)

## What runs in the font

Supply one lowercase caption, the separator `|`, a deterministic tape of 3,073 uppercase or base32 characters and a final period. Use one unbroken left-to-right shaping run. The first random character selects pose and backdrop controls. The remaining 1,536 pairs choose reveal time and categorical quantile for the 48 × 32 lattice. Repeating the same string repeats the result.

1. GSUB recognizes finite phrases and selects actor and environment conditions. The foreground and background banks hold learned probability classes, including shared handling of boundaries.
2. Eight masked reverse steps read a frozen observation of the four adjacent latent sites. Unseen, dark and light states give 81 contexts. A compiled categorical model uses those observations and the supplied quantile to reveal a code. The PLAY axis selects a prefix of the computation.
3. The joint model uses 12,288 visual codes. Each predicts 4 × 4 colors at 192 × 128 or 2 × 2 at 96 × 64. GPOS places the symbols and COLR/CPAL paint outlines. The two joint tiers share every GSUB byte.

The compiler distills neural fields and distributions offline. A stock shaper evaluates the resulting lookup program. No neural training library or external inference process runs in the browser. The phrase grammar, camera buckets, finite control banks and mapping of parts to teachers constrain the output. Different seeds can select a different stored posture or draw different local codes. The latter usually changes texture more than silhouette. A parser match alone does not establish visual correctness.

## Rebuild from verified arrays

Use a separate working copy. The compiler writes generated files alongside its inputs. These commands run from `diffusion/latent` and require no GPU, reference artwork or network. Tested with Node 22.22.0, Python 3.13.13, NumPy 2.3.4, FontTools 4.69.1, uharfbuzz 0.57.0 and Pillow 13.0.0. Allow several GB of memory and disk space. On Windows use UTF-8 mode.

```sh
python -B -X utf8 rebuild_hd.py unified unified96
python -B -X utf8 unification.py unified unified96 --pair unified unified96 --out inventory-recheck
python -B -X utf8 castproof.py unified --dest fresh-proof
```

The first command expands the learned exports, checks fingerprints and compares each featured sentence at all stages against the numerical implementation. The browser command needs a local Chrome installation, the repository browser test dependencies and permission to launch a temporary profile. It writes a self-contained HTML proof and verifies center colors with scripts disabled. For the complete spelling and trajectory check, run `python -B -X utf8 validate.py detail/unified --stages` in a disposable copy. It takes substantially longer.

Recreate the historical stages as needed.

```sh
python -B -X utf8 reproduce.py --study
python -B -X utf8 rebuild_hd.py nearest modal context curves native2048 native12288 high
python -B -X utf8 rebuild_hd.py cast cast96 cast-first cast-first96 cast-nearest refined hybrid wide wide96
python -B -X utf8 rebuild_hd.py overland overland96 focusfit focusfit96
python -B -X utf8 skyfreeze.py
python -B -X utf8 vocabcompile.py 1536 3072 6144 12288 --restore
python -B -X utf8 unification.py --out baseline-recheck
```

The first command includes the 24 × 16 latent baseline. The Sky programs use their own hierarchical protocol. The optional [neighboring-prior experiment](../skycontext/README.md) has a separate compact restore. [Overland's editor](../overweb/README.md) and the other browser labs have their own source, input and delivery checks. Build their TTF dependencies first. The local copies of INPUTS.sha256 pin this checkout's QA sources. Historic source pins are retained separately wherever those files have changed.

## Fitting and interpretation

Full corpus generation, fitting and calibration are separate from the CPU rebuild. See [Cast](../caststudy/README.md), [Overland](../scenestudy/README.md), [scene readers](../sceneeval/README.md) and [ablation controls](../latentablations/README.md). Raw training tensors and large intermediate caches are local. The model checkpoints preserve sufficient statistics to rebuild the verified TTFs. GPU retraining can vary with library, hardware and precision.

* `unibank.py` freezes a balanced split of 1,728 Cast and 1,728 Overland training views. It fits a weighted 4 × 4 visual vocabulary and learns the smaller readout on the same assignments. Reconstruction uses held images as encoder inputs and cannot establish generation quality.
* `uniface.mjs` and `uniface.py` produce training-only pigment-role labels and fit the new head field. A rabbit motorcyclist borrows the shared fox rider body. Cast actors have a fixed viewpoint. Some background layout families share the nearest type of ground. The authored assignments appear in `uniplan.py`.
* `unifield.py` uses training-only projections for calibration. It separates generation from fitting. The public banks are built from generated poses and fresh style noise, with no reference-image posterior. The joint fit excludes eight reserved combinations by semantic tuple. Earlier specialists can have had prior exposure.
* `denoise.py` fits the reverse model. Unified used 13,500 updates, eight quantiles and temperature 0.48. `audit_export.py` checks all exported choices independently. `overbuild.py unified --bank unibank --fold --sparse` compiled the pair after fitting. Use the frozen rebuild for exact replay.
* `unification.py` checks all 64 requests at ten seeds. The joint model accepts 28 of 56 positives. It rejects all eight negative controls. It is a step toward a general-purpose model. It still has a short list of supported domains.
* `uniretention.py` compares the joint output with 1,296 Overland requests. The same tape can select different poses or skies in a new bank. See the exact plan-match counts in `detail/unified/retention/checks.json`. Physical scores are learned reader estimates, with their own errors.

All native runtime tests use the font only. The browser UI can inspect the spelling and build the tape. It does not predict pixels. The outside photo and sprite pilots are separately documented, and no externally sampled images from those pilots enter the joint model.
