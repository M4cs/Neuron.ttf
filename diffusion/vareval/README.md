# Matched-seed study · 28 December 2026

## Result

**The first larger-data run changes detail while the motorbike silhouette stays almost fixed.** At matched seeds the robot renders differ in 8.36% of their RGB pixels between Unified and varsize10. The foreground field overlaps by 99.43% and rendered edge F1 is 96.94%. Within each model, the lower motorcycle and rider band has 99.8% mean silhouette IoU across the 120 seed pairs. The front axle keeps the same plan coordinate [27, 50]. Upper silhouette IoU is 85.3% in both models. The stable axle, contour and controls point toward changing motorcycle examples, poses and routing as the next test. These measures cannot establish perceived quality.

- [Native 16-seed comparison](varsize10/vs-unified/robot.png) and [larger sheet](varsize10/vs-unified/robot-large.png)
- [Original variation map](unified/evidence.png) and [larger-data variation map](varsize10/evidence.png)
- [Original metrics](unified/report.md), [larger-data metrics](varsize10/report.md) and [paired details](varsize10/vs-unified/comparison.json)
- [Script-free Chrome proof](varsize10/proof/chrome-robot.png) and [Firefox proof](varsize10/proof/firefox-robot.png)

Both fonts passed all 80 primary final-step comparisons with native HarfBuzz. Chrome 159.0.8154.113 and Firefox 162.0.2 each matched 80 frames per font using the raw TTF. Each 192 × 128 scene was displayed at 384 × 256. Across both models and both browsers all 31,457,280 device pixels matched the numerical result exactly. Chrome ran with JavaScript disabled in its profile. Both pages have no scripts and enforce a script-src 'none' policy. The external test harness reads text and bounds and takes screenshots. It does no on-page inference. These tests cover the final frame at one integer scale. Intermediate PLAY values, other zoom levels and varied devices remain separate checks.

## Fixed inputs

[panel.json](panel.json) has SHA-256 `1fd043cbca2bf7ad537254b6b60c57be4ef4240e0f53bcbd3f18d5f89baaeb8a`. Five exact captions share the 16 tapes for seeds 0–15. The first is **a robot riding a motorcycle through the mountains**. The finite parser accepts the unmodified input and resolves it to the default silver robot, profile camera and mountain sunset. Baseline subject ID 26 and action-specific world index 312 correspond to setting 0. The other captions cover a purple rabbit riding in the same mountains, a blue fox fishing by a canal, a blue toad driving under cherry blossoms and a golden cat playing piano by a pine lake.

The comparison line contains the caption, a vertical bar, the 3,073-character tape, and a final period. The first base-32 character carries the low five seed bits. The baseline uses `value % 10` for an authored pose slot and `floor(value / 10) % 3` for a background slot. Ten poses repeat after seed 9. These seeds cover background A ten times and B six times, with no C. Foreground and background fields are learned offline, using planned control rows. The remaining 3,072 characters specify one update time and one categorical draw for each of 1,536 tiles. The same line goes into the numerical sampler and original font. The evaluator refuses changes to caption semantics, tape, target resolution, and core transition shape. Any future change in slot count must be reported with its runs.

[exposure.json](exposure.json) checks both original source ledgers and the exact 3,456-row Unified joint split. Robot riding and cat playing keys had no positive source training rows, even though the Unified split did not explicitly reserve those triples. Rabbit riding in mountains was reserved and also absent from source training. Fox fishing in a canal had 132 domain training examples and zero joint rows. Toad driving in the grove had 72 and 72. Earlier specialist teachers trained under their own splits. These counts only describe the baseline. Recount exposure from every new source ledger before making generalization claims.

## Measurements

Each row averages 120 unordered pairs drawn from 16 fixed seeds. They share control rows and are statistically dependent. Different RGB values can come from changed palette, position, noise or geometry. The controls below probe these mechanisms separately. Their effects interact, so changes do not add up linearly.

| Archive key | Intervention |
|---|---|
| `pixels`, `latents` | Native result when available and independently computed final latent codes. Every primary line uses its complete seed. |
| `noise0` | Vary only the layout character, leaving seed 0's other characters intact. |
| `layout0` | Keep the layout character of seed 0 and vary all draw and update characters. |
| `noiseShift` | At each original layout, compare the original output to noise from the next seed with wraparound. |
| `actorOnly` | Use each foreground row with seed 0's world and noise. |
| `worldOnly` | Use each background row with seed 0's actor and noise. |
| `emptyWorld` | Remove the actor and keep noise fixed to expose scenery boundaries. |
| `counterfactual` | Remove the actor at each seed, keeping that seed's world and noise. |
| `alpha` | Diagnostic foreground field from opaque, clear and mixed condition codes. |

All controls are numerical interventions. Changing the first character or the rest of the tape is also possible in a font editor. The isolated layer experiments directly select evidence rows for measurement. No intervention, mask or teacher image enters the native comparison.

- **Foreground IoU** compares the model's estimated actor-plus-prop footprint at a 50% occupancy threshold. A field code below R is opaque, R is clear, and higher codes use one minus the normalized squared background coefficient of the mixed centroid in factors.npz. If the latter is missing the evaluator flags a coarse support fallback. This measures a conditional field, not ground-truth segmentation. The complementary mask describes visible background area. The rendered change mask compares the full scene with the actor-free numerical result under the same noise. Same-colored occlusion and altered nearby sampling can make these masks disagree.
- **Foreground edge F1** uses the actor-only control. A site is an edge when a pixel differs from its right or bottom neighbor inside the foreground mask. Matching permits a displacement of one output pixel per axis and uses the harmonic mean of both directed match fractions. A one-to-one palette permutation preserves these edges. Edges can still change with texture or noise. The scenery score uses the same rule on the background-only control. The optional centroid-aligned mask statistic removes integer shifts. Camera labels and plan anchors are recorded separately when available.
- **Similarity** requires both field IoU and foreground edge F1 to meet the cutoff. Results include 0.85, 0.90 and 0.95. A maximum independent set reports the largest subset with no similar pair for that threshold. This is a heuristic for repetition. It does not count perceived designs. At 0.90 the robot goes from 87 to 89 similar pairs and the separated subset stays at two. At 0.95 both have 16 similar pairs. All 120 pairs remain similar at 0.95 in the lower band of both bike prompts.
- **Bike band** uses rows 76–127, chosen before evaluating the larger-data run. This covers the lower rider and motorcycle together. The report keeps the upper-band results separate. Any new camera angle or large framing change limits the usefulness of this fixed crop.
- **Paired changes** compare the same seed and prompt across runs. The comparison JSON tests equality of the saved routing descriptors. It also reports mean changes for pixels in the common foreground and background. Within-run pair means use pigment indices. Across-run changes use RGB.

## Reproduce

Run from this directory. Use the workspace Python packages or install the versions listed in ../uniweb/requirements.txt. Source folders include ../latent/ for the frozen grammar, numerical reverse loop, TrueType verifier and detail products, ../latentweb/ for seed expansion and ../../qa/ for local browser drivers. The sampler pins common numerical-library thread counts to one and uses memory-mapped tables on CPU.

```powershell
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
$env:PYTHONDONTWRITEBYTECODE='1'
python panel.py
python coverage.py
python sample.py unified --native
python sample.py varsize10 --native
python measure.py unified
python measure.py varsize10
python compare.py varsize10
python evidence.py unified varsize10
python proof.py unified --engine chrome
python proof.py varsize10 --engine chrome
python proof.py unified --engine firefox
python proof.py varsize10 --engine firefox
python checks.py unified varsize10
```

For another run substitute its directory name under ../latent/detail. Omit --native for a pre-compiler numerical run. A separate --out name preserves intermediate results. Browser proof requires a native run. Append --prompts robot rabbit for a smaller browser panel. The full proof includes all 80 lines, accessible via CSS hash links, and one byte-identical TTF alongside the page. Browsers may block sibling local fonts under file URLs. Use an isolated loopback server for manual review.

```powershell
python -m http.server 8060 --bind 127.0.0.1 --directory varsize10/proof
```

Open http://127.0.0.1:8060/ or select a caption with #robot, #rabbit, #fox, #toad or #cat. Inspect text exposes the editable source. Reload to restore all lines.

Each numerical folder needs prior.json, sampler.json, decoder.u8, actors.u16, worlds.u16, fusion.u16, transition.u16 and route.u16 for pooled boundary products. Preserve codec.json for the palette, factors.npz for precise foreground diagnostics, and the corresponding sibling *-source/plan.json for interpretation of camera and anchor choices. A compiled run adds Latent.ttf and Latent.json. run.json captures source hashes and per-prompt controls. Per-subject NPZ archives contain the raw numerical arrays, the 120-pair arrays are separate, and browser reports record independent hashes for every sampled crop.
