# Cast gesture codes

This is an offline experiment with the frozen Cast Wide visual field. Only the baseline has been compiled into a font in this comparison. The additional plans here run through a numerical copy of its codebook, sampler and decoder. The preview matched all 184,320 frozen baseline evidence sites and all 120 comparison images from HarfBuzz before evaluating new motions. These checks concern the sampled panel, not arbitrary inputs.

## What changes with one digit

The fit uses the 15,840 training control rows. It checks their exact identity against the original split before fitting. No held-out mask, point or image enters the model. A ridge regression estimates mean geometry from actor, design and action. Each action has ten learned centroids of residual limb geometry. A representative command tuple from each cluster is selected by squared joint error and support count. Quantization downweights eye motion and suppresses prop-only changes.

For each of 12 cases and three familiar designs, all ten digits share the same camera, hip, facing, world, clothing, pigment, gear style and light. Half the runs keep the sampler tape fixed at zero. The other half use the digit to vary that tape. The six methods give 4,320 frames at each output size, paired through the same sampled tokens. The first six cases are novel actor/action pairs, the last six are familiar combinations.

- `noise` fixes the entire body. With varying tapes the held-pair actor mask distance was 0.039 but neither wrist moved.
- `authored` uses the existing motion commands from each of the first ten slots.
- `learned` predicts rounded joints from the mean plus the learned residual.
- `projected` uses the learned commands with the original fitted command-to-joint map.
- `hybrid` replaces individual predicted coordinates when within-cluster standard deviation exceeds 0.7 native pixels.
- `stretch` multiplies the residual displacement by 1.75. This deliberately explores poses beyond the training distribution.

## Fixed tape, six held pairs at 192 × 128

Each row evaluates 180 images. Motion is mean Euclidean distance per wrist across the 45 pairs of digits per design. Support counts plans whose wrist pair relative to the hip occurs in training for that action. Actor distance is mean one minus predicted-mask IoU. Contact uses the independent Cast readers and is a diagnostic proxy.

| Method | Recovered limb states / 10 | Wrist motion, native px | Actor distance | Support | Contact / 180 | Steering direction / 30 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed | 1 | 0.00 | 0.000 | 100% | 170 | 30 |
| Existing | 9 | 2.06 | 0.144 | 100% | 173 | 30 |
| Learned | 10 | 2.06 | 0.146 | 92.8% | 172 | 30 |
| Projected | 10 | 2.09 | 0.145 | 100% | 174 | 30 |
| Hybrid | 10 | 2.04 | 0.144 | 96.1% | 173 | 30 |
| Stretch | 10 | 4.27 | 0.203 | 15% | 159 | 22 |

A state is an exact integer tuple of two hands, two feet and neck. Ten distinct tuples can differ by very little. In the projected plans, 60% of digit pairs move the wrists by at least 2 native pixels and 16.7% by at least 3. Existing pose data contain just 9 relative wrist pairs for reading or fishing, 12 for driving, 27 for guitar or flying, and 36 for keys. The planner increases state coverage without a clear perceptual gain. Extrapolation increases visible spread at the expense of alignment and legibility. Increasing the range of well-supported source poses is the next useful direction.

On varying tapes the high-resolution projected method has 5% composite error across the same held cases. Sorting by the weaker of recognition and attachment confidence gives 1 error in the top 162/180 and none in the top 135. This is retrospective selectivity, with the denominator shown. No pictures are excluded from the main results.

[Ten learned projected gestures](pilot/ten.png) shows two rows each of toad, cat and owl. [Comparison](pilot/trade.png) shows the first five digits for toad then cat. Each group of three rows uses existing, projected and extrapolated motions.

## Reader failures

The direct wing-root reader localized 130/192 correct high-resolution lop rabbit roots within two native pixels. Estimating the mount from the torso increased this to 192/192 but accepted 106/192 deliberately shifted wings as attached. A dedicated image-only classifier trained on 2,640 nonrabbit flying poses and their controlled rerenders correctly classified all 192 lop examples in each of three conditions at both resolutions. The controls are attached wings, a 14-pixel shift and removal. Its three readers all marked the ten lop Wide renders and ten projected variable-tape renders attached at each resolution. These coarse checks do not certify finer anatomy or normal attachment under every corruption.

When changing only robot red versus bronze on 2,304 source examples, three of four palette entries coincide. The only changed pixels swap palette entries 7 and 8. Across all poses just 1.21% of robot pixels change at 192. On 288 held reading poses the mean is 52 pixels per high-resolution frame, or 0.212% of the whole frame. This makes classification sensitive to highlight fidelity.

## Reproduce

Use Node with built-in zlib.crc32 and Python 3.11 with NumPy, PyTorch, uharfbuzz and the sibling latent model dependencies. Keep the original Cast study under ../caststudy, the Wide model and decoder pair in ../latent/detail, its controls under ../latent/cast, and frozen readers under ../casteval. Generate the Cast corpus first. Restore the compact Wide comparison pixels with `python archive.py --expand` from ../casteval if needed. Verify the selected files before rebuilding. In a separate copy of this directory run these commands with the same relative sibling layout.

```
node verify.mjs
python learn.py
python preview.py
python readers.py
python measure.py
node sheet.mjs
node color.mjs
node wings.mjs --train
node wings.mjs
python wingcheck.py
python wingreader.py
```

Use `python wingreader.py --train` to refit the small wing classifiers. GPU training may vary by platform. The compact bundle includes the original checkpoints, exact plans, sampled tokens, numeric predictions, per-image scores and grouped summaries. Large temporary source-control rasters are regenerated from the original vector brushes. The comparison images use the exact stored numerical samples and Wide tile book. No image reader participates in font execution.
