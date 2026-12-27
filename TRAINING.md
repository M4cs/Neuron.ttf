# Reproducing the three editions

The checked-in checkpoints are sufficient to build and verify each release with the root scripts. For fresh training, install the dependencies in requirements.txt. Use a CUDA-enabled PyTorch build for GPU training. The original fits used PyTorch 2.4.0 with CUDA 12.4. CPU execution is available and substantially slower. Float reductions and library differences can affect a new fit. Only compilation from the frozen checkpoints is expected to reproduce the release hashes.

```sh
python train.py xl diffusion/runs/sample-xl --prepare
python train.py xl diffusion/runs/sample-xl --device cuda --measure
python train.py hd diffusion/runs/sample-ultra --device cuda --measure
python train.py max diffusion/runs/sample-max --device cuda --measure
```

The first command prints the pipeline. Each training run needs its own fresh directory. Reserve several GB per run for observations, checkpoints and compiled assets. To change the fit, use the individual commands printed with `--prepare`. Run from the repository root. The measured sampler sweep is optional.

## Data and split

The base vocabulary in `diffusion/multiscale/catalog` names the original 1,982 objects and 128 scenes. The trainer appends 80 original drawings in tools.json and motion.json and 16 procedural environments in `diffusion/scenic/stages.py`. The earlier indexed designs are in `diffusion/ultra/corpus/shapes.json`, `diffusion/expand/out/extra84.json` and `actions84.json`. The indexed arrays are already present. No source image downloads or drawing dependencies are required.

For each label the trainer constructs 144 categorical views directly at the target size. Object augmentations vary scale, subpixel position and angle. Scene generators vary their geometry. The first 120 views train the model. The last 24 evaluate stability on those same labels. This split measures reconstruction under small perturbations. It cannot establish recognition of unseen concepts.

## Model

1. Fit binary spatial features and shared signed filters for a six-by-four grid of blocks. XL, Ultra and Max use blocks of 12, 16 and 24 cells and initial widths of 960, 1,536 and 2,560. Three residual bits per location bring the final widths to 1,392, 2,304 and 4,288.
2. Train a categorical denoiser at random noise levels for 16,000 updates of 6,144 sampled examples. A local example includes a corrupted center, information from its four neighbors and a projected spatial condition. Each edition has its own weights.
3. Evaluate the network on the CPU for 16 steps, 320 conditions and 256 contexts. Export 15 cumulative thresholds for each 16-way distribution. An annealed temperature trades variety for cleaner interiors. The archive retains the weights with binary entries packed losslessly.
4. The compiler lowers these probabilities, the projection, sampler, lexicon, placement and colors into OpenType. Run `python verify.py --posterior` to rebuild all threshold bytes from the embedded checkpoint and check the outputs of real shaped lines.

Keep manual language coverage, learned visual conditioning and script-free playback separate when evaluating a change. A new synonym changes parsing. A new drawing changes the training distribution. An unseen scene that works can still rely on an authored pose.
