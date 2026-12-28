# Neuron.ttf research

How capable can a learned, generalizable text-to-image model become when its entire inference runtime is restricted to native, unmodified OpenType shaping?

**Product objective.** Build one general-purpose text-to-image model with different resolution tiers. Choose a resolution once, then type any supported prompt into that one self-contained font. All tiers should understand the same words, relationships, poses, styles and scenes. Improve the smaller tiers alongside the larger ones. All runtime routing, sampling and rendering belong in the font.

## Resume here · 2026-12-28 02:11 UTC

**Goal 9 sets the integration objective. Goal 6 remains the leading research track.** Read all nine permanent goals on resume and run the shared regression panel before combining capabilities. Preserve both advances. Sky V runs two stochastic stages in the font, while Overland improves character interaction and landscape detail within 32 MB using one stochastic latent grid. Its fine hand and steering details degrade.

- **Release boundary** — `main` at `c3948f3` contains the XL, Ultra and Max release. Later documentation commits on main do not promote research models. Keep the public site, deployment, DNS and release binaries unchanged. Use the private `research/latent` worktree for experiments. Check `git worktree list` and `git status --short --branch` before writing. Do not replace unrelated edits.
- **Evidence** — [measurement index](research/evidence.json), [Wide samples](research/wide.png), [Sky stages](research/sky.png), [matched decoders](research/decoders.png). All paths below are repository-relative on `research/latent` unless marked otherwise. Until the private research checkpoint is pushed, use the existing worktree. The main checkout is the authoritative copy of this guide.
- **Checkpoints** — preserve the first 24 × 16 → 96 × 64 proof and `diffusion/latent/design/fit/split`. From `diffusion/latent` run `python -B -X utf8 rebuild_hd.py context cast cast96 wide wide96 overland overland96` and `python -B skyfreeze.py` for script-independent binary comparisons. Rebuild the staged research packages before any handoff. Release instructions remain in [README](README.md).
- **Next** — the shared evaluation inputs are frozen in [unification-v1.json](research/unification-v1.json). Run `python -B unification.py` in `diffusion/latent` after restoring the checkpoint fonts. Compare exact parsing and rejection by checkpoint first. Train a shared student for a pair of domains with disjoint skills, then compare the same inputs across resolutions. Recheck the specialist results when any model gains a capability.
- **Active work** — the four importance-weighting arms and both Overland resolution checks completed. In `diffusion/latent` check `detail/focusplus-denoise.log`, `detail/focusplus/sampler.json` and `detail/focusplus/programs.json` before resuming. The 15,616-condition fit is complete. Compile the larger bank under the byte ceiling, test contact against the frozen readers, and preserve the controls. `diffusion/{scalingstudy,overlanguage}` cover scaling and language. Raw training directories and logs are local.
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

**New evidence.** Original Overland artwork has 1,728 train, 216 calibration and 1,944 test views, with fox driving, robot riding and toad fishing withheld for every design. Of the tests, 972 withhold just these pairings, 648 just a design, and 324 both. Its 12,288-token encoder reconstructs 97.83% of high-resolution pixels on held action pairs. This compression score is separate from caption-driven sampling. Equal-sized training sets of 1,728 views gave 96.44% Cast and 96.54% Overland reconstruction with the mixed 6,144-token book. Dedicated books achieved 96.75% and 96.86% respectively on 1,944 test scenes each. See `diffusion/scenestudy` and `diffusion/latent/detail/{overbank/quality.json,cross/6144/results.json}`.

**External pilots.** The 16 × 16 Atlas pilot screened 102 sprites, fitting on 86. Heavy mixing hurt large-image reconstruction. In the four-photo pilot edge-aware abstraction reduced isolated pixels while slightly worsening color error. Estimated pose matched 23 of 36 visible joints before fitting to equipment anchors. Evidence is preliminary. Outside imagery, derivatives, teacher weights and restricted datasets stay out of distributed models. See `diffusion/{atlasstudy,photostudy}/README.md` for attribution, terms and limitations.

**Limits and next experiment.** These are procedural designs with common rendering conventions. Hold out entire source families and artists in the new corpora, then compare zero-shot synthesis against explicitly labeled per-asset adaptation. Evaluate silhouettes, foreground color and caption alignment separately. Withholding an actor from decoder training tests transfer of local texture. It does not show that the text model can invent that actor.

## 3. Learned relationships and physical interactions

**Hypothesis.** A shared landmark model should transfer grip, posture and occlusion to withheld triples. **Measured** with the 192 × 128 image-reader ensemble. On six held combinations, majority contact improved from 173/192 for Cast to 182/192 for Wide. Toad driving went from 26 to 32/32, and cat playing keys from 29 to 31/32. In the matched Cast control, original drawings scored 188/192, their decoded latents 187/192 and free runs 173/192. The largest loss appeared in generation. See `diffusion/casteval/{README.md,wide-contrast.json,diagnosis-2.png}`.

**Overland diagnostic.** A free draw first uses low-dimensional posture and style combinations, a pose regression, 11 fitted visual fields, and a visibility order estimated from training overlaps to prepare conditional probability banks offline. Only the quantized distributions, grammar, sampling and learned decoding ship in the font. On 432 withheld combinations at 192 × 128, a calibrated contact reader scored 98.1% before compression, 84.0% after nearest-token compression of those predictions and 63.7% after native sampling. For the robot rider it scored 94.4%, 56.9% and 22.2%. A separate local reader identified both palms in 144, 123 and 87 out of 144 rider images. These disagreements call for visual inspection. See `diffusion/latent/{overactor.py,overplan.py,overcontrol.py}` and `diffusion/sceneeval`.

**Limits and next experiment.** The pose and visibility predictors are learned, while control definitions and the interaction vocabulary are constrained. Specific readers can mislocate wing attachments. Keep parse errors separate from anatomy, light, grip and depth. Compare held Overland triples and rider transfers using both painted evidence and landmark perturbations. Inspect merged wheels and paws in addition to reader scores.

## 4. Meaningful generative diversity

**Hypothesis.** A learned structural draw can change anatomy at fixed camera and palette. **Measured** in the pose lab. Changing one control digit moved the estimated eye in the requested direction in 93.85% of 764 nonzero interventions. Exact magnitude matched in 70.55%. Several Wide seeds still yield nearly identical silhouettes. Most broad changes come from the finite control bank. See `diffusion/latentplan/{measurements.json,eyes.png,README.md}` and `diffusion/latentablations/diversity.json`.

**Limits and next experiment.** Use ten predetermined seeds per prompt. Hold framing, design, gear, palette and local noise fixed in separate controls. Compare silhouettes, limb displacement, contact and human judgments. Test a lonely robot fishing beneath cherry blossoms at sunset. Record camera changes separately. Ten byte-distinct images alone are weak evidence.

## 5. Expanded receptive fields without exponential table growth

**Hypothesis.** Directional summaries, factored lookups and multiple scales can improve edges at fixed state count. **Measured** on a second 768-line panel in `diffusion/castcontext/{README.md,confirm-2.json}`. A learned review pass reduced high-resolution excess edges at joins from 22.65 to 20.02 percentage points. Piano contact slipped from 125/128 to 120/128. Median shaping approximately doubled.

**Limits and next experiment.** Check whether sharing the same pattern across nouns saves glyphs for wider context. At 6,144 entries, six separately learned 1,024-entry books contain only 3,025 distinct patterns. The shared book reached 96.77% pixel accuracy against 93.58% for separate books. It recovered 784 additional pixels per frame on average. Training a separate shared book with each test noun omitted still achieved 96.70% in reconstruction. On 384 identical generated latent runs, the shared readout matched 99.31% of Wide pixels and 0.9691 edge F1. Separate readouts matched 97.55% and 0.8928. This compares to Wide, not a human preference or caption score. Next measure hand and eye errors at a fixed byte budget. Preserve the no-review model. See `diffusion/latent/{vocabfit.py,vocabscore.py}`.

## 6. Latent diffusion inside OpenType

**Highest priority.** A learned discrete bottleneck should let the font sample a small spatial state, decode new detail, and support higher output resolution without a full-resolution conditioning shortcut.

**Measured reconstruction.** The frozen low-resolution 48 × 32 codes improved from 92.65% exact for doubling to 94.86% for the learned contextual decoder on 3,319 held views. It recovered 35.08% of edges inside doubled pixels. The separate Cast high-resolution encoder with a paired low-resolution readout scored 93.89% doubled versus 97.69% native and recovered 71.45% of inner edges on 10,368 held views. All held frames improved, but the encoder had seen the high-resolution image in this second compression experiment. A decoder trained solely on sampled mistakes fell to 92.52%. Larger codebooks still produced visible join discontinuities in free samples. See `diffusion/latent/detail/{context/quality.json,cast/paired.json,refined/paired.json}`.

**Measured generation.** Sky samples 384 parent codes over eight bins. Each parent selects the distributions for four child locations. Eight more bins sample 1,536 children, then shared 4 × 4 predictions paint 192 × 128. The native TTF matched 2,654,208 parent and 10,616,832 child states plus 320,864,256 displayed pixels over 768 runs. The second pass changed only about 0.83% of pixels on the first panel. Much of the background remains flat. See `diffusion/latent/{skybuild.mjs,skycheck.py,detail/sky-loop/validation.json}`.

**New native results.** Sky V substitutes a variational landscape teacher trained for 12,000 updates. Its 23,550,460-byte font matched 768 trajectories, all 17 stages and both latent traces. The learned continuous model operates offline. Both browser proofs work with scripts disabled. In a separate, single-grid model, Overland uses a 48 × 32 latent, 9,216 distinct condition classes, 12,288 visual codes and eight sampled mask-reveal passes. A font-only Chrome proof matched 294,912 cells on 12 scenes. Grammar constraints and whole-scene control choices remain finite. A setting, lighting, pose or character choice is not independently invented by the local sampler. See `diffusion/latent/detail/{sky-v/validation.json,overland/programs.json,overland-panel.png}`.

**Next experiment.** Identify the detail lost at each step between teacher, visual quantization, clustered field and actual sample. Compare static and sampled neighboring evidence in the second Sky pass. Shortlist on independent probes, native rendering and matched seeds.

## 7. Learned language understanding

**Hypothesis.** Compositional caption features can infer familiar actions from unfamiliar verbs and abstain on unsupported ones. **Measured** with the six-action, WordNet-informed fallback. All 1,995,000 authored spellings retained their selections, covering 2,880 scene controls. The learned fallback accepted 29/60 held-out verb families, 4/60 same-object negatives and 0/10,000 nonsense words. “Locks a car” and “orders a book” can select incorrect actions. See `diffusion/castlanguage/{README.md,SOURCE.sha256}`.

**Limits and next experiment.** Lexical features can include held-out words. New wording does not imply newly learned poses. Freeze a fresh human-written panel with negation and wrong-object traps. Compare a character classifier, lexical embeddings and training-only distillation. Track abstention and false positives separately.

## 8. OpenType computational limits and scaling

**Hypothesis.** A fixed dictionary can absorb more training observations without linear font growth. **Measured** for Wide high at 63,627,852 TTF bytes, 62,060 glyphs and 3,529 lookups. The 96 and 192 variants share GSUB bytes. Their nine stages matched 45,121,536 latent decisions per font over 3,264 strings. The high median shaping time here was 5.77 ms in a HarfBuzz 15 sweep. Sky uses 22,775,692 TTF bytes. Loading, painting and browser sanitization have different costs. See `diffusion/wideweb/RESULTS.md`, `diffusion/latent/detail/wide/validation.json` and `diffusion/shapebench`.

**Under the byte ceiling.** Overland high is 29,615,832 bytes, 53,490 glyphs and 3,826 lookups. The 29,444,128-byte lower-resolution build uses identical GSUB bytes. All 3,675,600 supported spellings select the intended controls. These collapse to 1,296 semantic combinations. High matched 23,224,320 intermediate states and 371,589,120 cells, median shaping 6.17 ms on this machine. GSUB takes 28,453,610 bytes, so visual dictionary compression alone has modest benefit.

**Proposed sweep.** Cap raw TTF size at 32,000,000 bytes. Train at 10k, 50k, 100k, 500k and 1M unique examples as rights, disk and data permit. Track support, quality, distinct nouns, lookup count, live glyphs, peak RAM, load, shaping and browser parity. Separate format limits from shaper, sanitizer and compiler limits. No large-scale sweep has been completed.

## 9. Model unification and knowledge consolidation

**Hypothesis.** A shared language representation, spatial latent vocabulary and decoder can retain specialist skills, combine them in previously unseen scenes and transfer improvements to smaller outputs. A single self-contained font at each resolution must handle all supported prompts. Users should never choose a subject-specific font. No external runtime chooses a specialist. Preserve native OpenType shaping and script-free proof.

**Status and evidence.** Overland is an initial two-tier control. Its 96 × 64 and 192 × 128 fonts have identical GSUB programs. Each matched 23,224,320 latent states. The two-tier result covers three characters and three activities. The shared visual dictionary test in Goal 5 supports local motif reuse. Neither establishes a general-purpose model. Preserve every specialist as a frozen baseline and possible teacher.

| Source of knowledge | Contribution to test | Checkpoint or code |
| --- | --- | --- |
| XL, Ultra and Max | Broad nouns, modifiers and scene vocabulary | `diffusion/{xl,hd,max}` at release `c3948f3` |
| Latent First and HD | Stochastic spatial codes and learned high-resolution decoding | `diffusion/latent/{audit,design/fit,detail/context}` |
| Cast and Wide | Character design, geometry, visibility, grips and contact | `diffusion/latent/detail/{cast,wide}` |
| Sky V | Coarse-to-fine landscape generation | `diffusion/latent/detail/sky-v` |
| Overland | Integrated interactions, lighting and scenery within a bounded font | `diffusion/latent/detail/{overland,overland96}` |

**First experiment.** [The frozen regression suite](research/unification-v1.json) covers 64 prompts × 10 fixed seeds. Keep its 56 positives and eight rejection controls in the results. A byte-identical tape is meaningful only among models with the same input protocol. Pin semantic tuples from the transfer family outside joint fitting. Inventory coverage before training. Include previous skills, unsupported requests, held combinations and cross-domain challenges. Examples include a blue toad riding a motorcycle through Tokyo, a floating medieval castle, a red panda eating noodles, a spaceship approaching a planet, an autumn village, a robot painting a wizard, a purple whale in space and a house inside a mushroom. Keep exact wording alongside paraphrases, same-object negatives and nonsense. Separate publicly discussed probes from genuinely unseen evaluation. Unsupported cases remain in the denominator.

**Candidates.** Compare joint training with shared semantic and latent representations and a shared decoder, internal learned routing between reusable modules that compose within one font, and distillation from several specialist teachers into a compact student. Mix original art with external training data only after it is vetted. Test hybrids, capacity allocation, knowledge transfer and catastrophic forgetting. Merely packing the old demos into one file does not demonstrate shared knowledge.

**Acceptance and reporting.** Score the best appropriate specialist per task on the same frozen inputs. Compare every tier to that reference and to its previous version. Report exact parsing, semantic equivalence, subject and relation recognition, contact, occlusion and depth, scene detail, diversity at fixed camera, earlier-skill retention, bytes, latency, memory, and numerical and browser parity. Show per-skill gains and regressions, including rejected prompts and failed renders. Require a self-contained TTF and a script-disabled comparison with zero reference mismatches on the verification panel. Cross-domain gains must be visible and previous-skill losses disclosed. No claim of consolidation on parser counts alone.

**Open questions.** How many distinct subjects can a shared representation support before geometry or vocabulary is lost? Can routing generalize to a previously unseen pairing? Can a smaller decoder preserve an interaction that occupies only a few pixels? Compare 72 × 48 at 8–16 MB, 96 × 64 at 16–32 MB, 192 × 128 at 32–64 MB and 384 × 256 at 64–120 MB as illustrative planning ranges only. The one-model, multiple-resolution requirement is firm. These ranges are neither release commitments nor required names.

## Handoff protocol

Update the resume block, measured values, failure cases and next commands after material changes and before handoff. Record branch, artifact hashes, split manifest, training configuration and pending job log. Preserve this numbering. Keep novel runs separate from previously verified outputs. A failed proof stays recorded with its failure reason.
