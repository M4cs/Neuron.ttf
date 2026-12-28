# Neuron.ttf research

How capable can a learned, generalizable text-to-image model become when its entire inference runtime is restricted to native, unmodified OpenType shaping?

## Resume here · 2026-12-28 01:34 UTC

**Priority 6 is first.** The Sky prototype runs both stochastic stages in the font. Its fine stage changes too little. Keep Wide available for people to try while testing more informative landscape priors. The eight numbered goals below are permanent. The dataset work supports them.

- **Release boundary** — `main` at `c3948f3` contains the XL, Ultra and Max release. Later documentation commits on main do not promote research models. Keep the public site, deployment, DNS and release binaries unchanged. Use the private `research/latent` worktree for experiments. Check `git worktree list` and `git status --short --branch` before writing. Do not replace unrelated edits.
- **Evidence** — [measurement index](research/evidence.json), [Wide samples](research/wide.png), [Sky stages](research/sky.png), [matched decoders](research/decoders.png). All paths below are repository-relative on `research/latent` unless marked otherwise. Until the private research checkpoint is pushed, use the existing worktree. The main checkout is the authoritative copy of this guide.
- **Checkpoints** — keep the first 24 × 16 → 96 × 64 proof, `diffusion/latent/design/fit/split`, `diffusion/latent/detail/context`, `cast`, `wide`, `sky8` and `sky-loop`. Check their manifests before training. In `diffusion/latent`, run `python -B -X utf8 rebuild_hd.py cast cast96 wide wide96` for byte-level checks. The staged Sky program uses `node skybuild.mjs detail/sky-loop --trace` then `python -B skycheck.py sky-loop --keys 48 56 63` after restoring fitted decision tables. Release instructions remain in [README](README.md).
- **Next** — inspect `detail/sky-v.log` and `detail/vocabscore.log` in the active latent training directory. The 12,000-update landscape teacher, its 23,550,460-byte categorical projection and the four-budget reconstruction sweep finished. Browser tests of the new teacher and cross-source data audits are next. Look for `sky-v/Sky.ttf`, `sky-v/coarse/export-check.json` and `vocab/<budget>/usage.json` before relaunching. Compare 8 and 16 steps at fixed prompt, scene slot and noise. Then shape the shared and specialized readouts with identical sampled codes and the same camera. A completed training loss is insufficient evidence.
- **Dataset lanes** — Atlas screening → 2 and 4. Rights-checked photo conversion and rider geometry → 2 and 3. Original Overland scenes → 2, 3 and 4. Shared vocabulary → 5, 6 and 8. Check `diffusion/{atlasstudy,photostudy,scenestudy}` and `diffusion/latent/detail/vocab`. These are small research subsets. Keep outside material quarantined until item-level provenance and visual review. No bulk download is planned.
- **Blocking questions** — can the second pass recover meaningful detail, can unseen interactions stay legible, and can the model add nouns without proportional storage? No current result establishes arbitrary language understanding or open-domain synthesis.

### Rules for every result

Keep all learned runtime operations inside standard GSUB, GPOS and COLR. Python and GPU work belong to fitting, compilation and independent checks. JavaScript can prepare random input, drive the UI or measure rendering. A repeated string is deterministic. Identify authored parsing, fitted global control choices, compiled local decisions and stochastic draws separately. Keep training and held-out source identities disjoint before augmentation.

Reconstruction encodes a reference and tests a decoder. Free generation must use only words and random symbols. Never feed the test image, target latent, hidden pose, masks or retrieved exemplar into a free run. A matched-pose diagnostic must be labeled explicitly. Freeze prompts, palettes, camera, splits and random tapes before evaluation. Check intermediate IDs, visible colors, placement and actual browser output with scripts disabled. Report negative results and keep old checkpoints. Automated readers and matching glyphs do not certify perceptual quality.

## 1. Diffusion ablation and scientific validation

**Hypothesis.** Neighbor-aware sampling should improve shape beyond a strong conditional field. **Measured** on 847 distinct Four Shores captions with fixed tapes. Mode, independent, masked, full, weak-field and 8/32-bin controls ran in native fonts. The eight-bin sampler changed 6.47% of pixels vs independent draws. Smoothed conditional loss improved by 0.0666 nats/site. A 32-bin refit roughly doubled shaping time with little free-generation benefit. The field supplies most recognizable geometry.

**Limits and next experiment.** Candidate truncation leaves some targets unsupported. Keep the scoring smoothing explicit. Run the corresponding independent, conditional and reduced-condition controls separately at each Sky level, then measure edge continuity, viewer preference, patch seams and runtime. See `diffusion/latentablations/{README.md,conditional.json,quality.json,steps.png}` and `diffusion/skycontext`.

## 2. Generalization beyond training artwork

**Hypothesis.** Shared parts should transfer between artists, designs, poses and compositions. **Measured** on Cast with 27,648 paired original views split before augmentation. There are 15,840 training and 1,440 calibration views. Of 10,368 tests, 3,456 hold out actor–action pairs, 5,760 hold out designs, and 1,152 hold out both. See `diffusion/caststudy/{split.mjs,freeze.json,README.md}` and `diffusion/latent/detail/castbank/quality.json`.

**Limits and next experiment.** These are procedural designs with common rendering conventions. Hold out entire source families and artists in the new corpora, then compare zero-shot synthesis against explicitly labeled per-asset adaptation. Evaluate silhouettes, foreground color and caption alignment separately. Withholding an actor from decoder training tests transfer of local texture. It does not show that the text model can invent that actor.

## 3. Learned relationships and physical interactions

**Hypothesis.** A shared landmark model should transfer grip, posture and occlusion to withheld triples. **Measured** with the 192 × 128 image-reader ensemble. On six held combinations, majority contact improved from 173/192 for Cast to 182/192 for Wide. Toad driving went from 26 to 32/32, and cat playing keys from 29 to 31/32. In the matched Cast control, original drawings scored 188/192, their decoded latents 187/192 and free runs 173/192. The largest loss appeared in generation. See `diffusion/casteval/{README.md,wide-contrast.json,diagnosis-2.png}`.

**Limits and next experiment.** The pose and visibility predictors are learned, while control definitions and the interaction vocabulary are constrained. Specific readers can mislocate wing attachments. Keep parse errors separate from anatomy, light, grip and depth. Compare held Overland triples and rider transfers using both painted evidence and landmark perturbations. Inspect merged wheels and paws in addition to reader scores.

## 4. Meaningful generative diversity

**Hypothesis.** A learned structural draw can change anatomy at fixed camera and palette. **Measured** in the pose lab. Changing one control digit moved the estimated eye in the requested direction in 93.85% of 764 nonzero interventions. Exact magnitude matched in 70.55%. Several Wide seeds still yield nearly identical silhouettes. Most broad changes come from the finite control bank. See `diffusion/latentplan/{measurements.json,eyes.png,README.md}` and `diffusion/latentablations/diversity.json`.

**Limits and next experiment.** Use ten predetermined seeds per prompt. Hold framing, design, gear, palette and local noise fixed in separate controls. Compare silhouettes, limb displacement, contact and human judgments. Test a lonely robot fishing beneath cherry blossoms at sunset. Record camera changes separately. Ten byte-distinct images alone are weak evidence.

## 5. Expanded receptive fields without exponential table growth

**Hypothesis.** Directional summaries, factored lookups and multiple scales can improve edges at fixed state count. **Measured** on a second 768-line panel in `diffusion/castcontext/{README.md,confirm-2.json}`. A learned review pass reduced high-resolution excess edges at joins from 22.65 to 20.02 percentage points. Piano contact slipped from 125/128 to 120/128. Median shaping approximately doubled.

**Limits and next experiment.** Check whether sharing the same pattern across nouns saves glyphs for wider context. At 6,144 entries, six separately learned 1,024-entry books contain only 3,025 distinct patterns. The shared book reached 96.77% pixel accuracy against 93.58% for separate books. It recovered 784 additional pixels per frame on average. Training a separate shared book with each test noun omitted still achieved 96.70% in reconstruction. Compare the shared and separate books on edge F1, fine boundaries and contact at identical final latent states. Preserve the no-review model. See `diffusion/latent/{vocabfit.py,vocabscore.py}`.

## 6. Latent diffusion inside OpenType

**Highest priority.** A learned discrete bottleneck should let the font sample a small spatial state, decode new detail, and support higher output resolution without a full-resolution conditioning shortcut.

**Measured reconstruction.** The frozen low-resolution 48 × 32 codes improved from 92.65% exact for doubling to 94.86% for the learned contextual decoder on 3,319 held views. It recovered 35.08% of edges inside doubled pixels. The separate Cast high-resolution encoder with a paired low-resolution readout scored 93.89% doubled versus 97.69% native and recovered 71.45% of inner edges on 10,368 held views. All held frames improved, but the encoder had seen the high-resolution image in this second compression experiment. A decoder trained solely on sampled mistakes fell to 92.52%. Larger codebooks still produced visible join discontinuities in free samples. See `diffusion/latent/detail/{context/quality.json,cast/paired.json,refined/paired.json}`.

**Measured generation.** Sky samples 384 parent codes over eight bins. Each parent selects the distributions for four child locations. Eight more bins sample 1,536 children, then shared 4 × 4 predictions paint 192 × 128. The native TTF matched 2,654,208 parent and 10,616,832 child states plus 320,864,256 displayed pixels over 768 runs. The second pass changed only about 0.83% of pixels on the first panel. Much of the background remains flat. See `diffusion/latent/{skybuild.mjs,skycheck.py,detail/sky-loop/validation.json}`.

**Next experiment.** Compare an independently sampled variational landscape prior with the baseline, freeze the child model, and vary parent versus child noise. Measure genuinely new fine edges, spurious detail and consistency. Require an actual no-script font proof before adopting it.

## 7. Learned language understanding

**Hypothesis.** Compositional caption features can infer familiar actions from unfamiliar verbs and abstain on unsupported ones. **Measured** with the six-action, WordNet-informed fallback. All 1,995,000 authored spellings retained their selections, covering 2,880 scene controls. The learned fallback accepted 29/60 held-out verb families, 4/60 same-object negatives and 0/10,000 nonsense words. “Locks a car” and “orders a book” can select incorrect actions. See `diffusion/castlanguage/{README.md,SOURCE.sha256}`.

**Limits and next experiment.** Lexical features can include held-out words. New wording does not imply newly learned poses. Freeze a fresh human-written panel with negation and wrong-object traps. Compare a character classifier, lexical embeddings and training-only distillation. Track abstention and false positives separately.

## 8. OpenType computational limits and scaling

**Hypothesis.** A fixed dictionary can absorb more training observations without linear font growth. **Measured** for Wide high at 63,627,852 TTF bytes, 62,060 glyphs and 3,529 lookups. The 96 and 192 variants share GSUB bytes. Their nine stages matched 45,121,536 latent decisions per font over 3,264 strings. The high median shaping time here was 5.77 ms in a HarfBuzz 15 sweep. Sky uses 22,775,692 TTF bytes. Loading, painting and browser sanitization have different costs. See `diffusion/wideweb/RESULTS.md`, `diffusion/latent/detail/wide/validation.json` and `diffusion/shapebench`.

**Proposed sweep.** Cap raw TTF size at 32,000,000 bytes. Train at 10k, 50k, 100k, 500k and 1M unique examples as rights, disk and data permit. Track support, quality, distinct nouns, lookup count, live glyphs, peak RAM, load, shaping and browser parity. Separate format limits from shaper, sanitizer and compiler limits. No large-scale sweep has been completed.

## Handoff protocol

Update the resume block, measured values, failure cases and next commands after material changes and before handoff. Record branch, artifact hashes, split manifest, training configuration and pending job log. Preserve this numbering. Keep novel runs separate from previously verified outputs. A failed proof stays recorded with its failure reason.
