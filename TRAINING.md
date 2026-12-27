# Rebuilding the models

A normal `node build.mjs` reads the stored weights and cumulative probability tables. That is the shortest path to the release fonts. Training runs separately and never needs network access after the Python dependencies have been installed.

## Repeat the experiment

In a fresh checkout, use a Python environment with the packages in `requirements.txt` and Node 22. The reference machine used Windows x64, Node 22.22, Python 3.13.13, NumPy 2.3.4, PyTorch 2.9.1 and CPU training. Reserve several GiB per experiment for working arrays and outputs. Timing depends strongly on CPU load. Run the editions one at a time on a laptop.

```sh
python -m pip install -r requirements.txt
python train.py xl diffusion/runs/xl-repeat --from-base
python train.py hd diffusion/runs/hd-repeat --from-base
```

Use an empty, **new** destination for each run. The program copies only the training and compiler inputs to an isolated workspace. It regenerates augmented samples, starts from the stored eight-step model, fits the additional classes and residual features, fine-tunes the denoiser, compiles a font and checks that its embedded weights reproduce the numerical sampler. The output is `<run>/diffusion/<edition>/out/Neuron.ttf`. The `run.json` file compares rebuilt data with the stored reference.

Omit `--from-base` to also train the initial projection and score model. Pass `--prepare` to create a scratch workspace and print all individual commands without training. The stage keeps the original input noise tapes, indexed training illustrations and word lists. Floating-point reduction order, random number implementations and compression library versions can change exact bytes across systems. The frozen inputs are the reference for byte-identical release builds.

## What is learned

1. **Base distributions.** `prism/data.py` builds the 72 × 48 grid and `ultra/data.py` builds 96 × 64. Each base subject and setting has 120 training observations and 24 held-out perturbations. The subjects are augmented indexed drawings. Settings come from the categorical scenery generators. Palette fitting assigns seven inks and a key color. Training arrays are large and stay outside Git.
2. **Spatial representation.** `project.py` fits binary embeddings and a shared signed linear filter for one block of 12 × 12 or 16 × 16 sites. Each subject or setting has 24 feature blocks. The base model has 704 or 1,136 channels. A block is an address into features. No training shape files are read by the font compiler.
3. **Denoising.** `learn.py` trains a categorical score model on randomly corrupted five-pixel crosses. The current site has 16 possible symbols. The four neighbors contribute one bit apiece, alternating between bit masks 8 and 4. Every training call mixes observations with uniform categorical corruption according to the noise schedule. The base runs use 9,000 XL or 11,800 Ultra updates with 4,096 observations per update.
4. **Growth.** `engine/grow.py` optimizes new features against a frozen shared projection. It adds 851 labels using 128 observations per label, with five restarts for XL and four for Ultra. `scenes.py` adds 48 settings. `poses.py` adds 32 reusable interaction poses. `scenes.py --supplement` adds 32 more settings. The additional poses are individual designs such as a horse with room for a rider. The joint prompts are composed through the grammar.
5. **Residual fitting.** `targets.py` reconstructs the training targets without the held-out shifts. `refine.py` fits three bits per direction in groups of four sites, using signed orthogonal bases. These channels and their weights join the original spatial projection. The larger model can closely memorize known shapes. The extra channels substantially reduce local reconstruction error, with a corresponding cost in storage and diversity.
6. **Time conditioning.** `finetune.py` fine-tunes the score network on the sixteen-step cosine schedule for another 3,200 updates with seed 807163. `sweep.py` integrates the predicted clean-state distribution with the discrete diffusion posterior, then rounds the 15 cumulative cuts for each distribution to 32 levels. The selected schedule cools the model's clean-state prediction toward the last step. `choose.py` combines the spatial weights and denoiser into the final checkpoint.
7. **OpenType compilation.** `engine/build.mjs` emits the text recognizer, grouped projections, layouts, random-state permutations, neighborhoods, probability tables, colors and positioning. The sampler uses integer operations at runtime. A full font also carries audit tables `DIFS` and `DIFW`. The compact web version drops the duplicate archival weights.

The relation grammar, camera maps and vocabulary are authored or derived from dictionaries. This model does not learn language from captions. The compiler combines those rules with the trained spatial representation and conditional denoiser.

## Inspect the probability tables

After a regular build, run

```sh
python diffusion/engine/audit.py xl --posterior
python diffusion/engine/audit.py hd --posterior
```

The audit checks sfnt checksums, the projection arrays, the representable integer range, all checkpoint hashes and the number of unique outlines. It loads the denoising network from `DIFW` and recomputes every reverse probability threshold, including table rows that a particular prompt may never use. The independent rendering test in `engine/checks.py` then checks real HarfBuzz runs against the NumPy inference implementation.

## Repeat the temperature sweep

After a `train.py` run, change into its scratch directory. This example uses XL. For Ultra substitute `ultra` for `prism` and `hd` for `xl`. Keep the two sweeps separate because each writes a `metrics.json`.

```sh
python diffusion/engine/sweep.py prism eight
python diffusion/engine/sweep.py prism sixteen --fit fit
python diffusion/engine/measure.py diffusion/xl/out eight
python diffusion/engine/measure.py diffusion/xl/out sixteen
```

These two commands measure the refined projection under both schedules. For the original projection, first run `node diffusion/engine/build.mjs --dir=poses/ --parser` and then use `poses` as the first argument to `measure.py`. Save the first two reports before reusing the sweep folders. The archived [measurements](RESULTS.md) cover the original 48 base settings. A full retraining run may shift the results slightly.

## Inputs and attribution

[Expansion sources](diffusion/expand/SOURCES.md) documents the indexed object targets, dictionary generation and optional vector import. [Scenic training](diffusion/scenic/README.md) and [additional settings](diffusion/scenic/SUPPLEMENT.md) document the scene generators. Source import uses `@resvg/resvg-js` 2.6.2, which is unnecessary for a normal build or a run from the indexed observations. The older `lite` and `ink` directories contain historical experiments and their own compilers. `prism` and `ultra` hold the base models for the current editions.
