# Free-form prompt evaluation

The two manually written English sets probe how a system interprets ordinary requests beyond its preferred examples. The wording, target labels, approximate alternatives and scoring code were frozen before examining model predictions. These cases reflect one author's judgment and the known concept inventory. No training list was supplied for comparison, so exact disjointness from prior grammar or training phrases is unverified. These cases are research fixtures, not usage logs or population estimates.

## Keep development and evaluation separate

Use calibration.json for development, with 19 visual requests and five abstention controls. Freeze the system before evaluating held.json, which has 170 visual requests and 30 controls. Do not tune on the held outcomes. Report any reuse explicitly. The two lists have no identical raw strings. They share one empty-input category after whitespace trimming.

The 170 held positives ask for two ordered subjects in 120 cases, one subject in 37 cases and only scenery in 13 cases. Their 277 subject slots use 108 distinct labels, including 15 intentionally outside the old noun bank. The list spans 53 actions or relations and 38 places. The first 40 rows are adjacent semantic pairs with alternative constructions. Other rows cover colloquial language, spelling errors, fragments, spatial order, occlusion, nested images, corrections, distracting foreground nouns and unfamiliar concepts. The longest raw prompt is 148 characters.

Each row contains text, subjects, verb, place, other, type and negative. Subjects follow semantic roles rather than surface order. A named prop may occupy slot two. Repeated actors can occupy both slots. In nested prompts the second subject may belong inside another image. The optional other list records visual details, negation and role constraints for human inspection. Negative means that a drawing request is absent. Some unusual concepts remain positive even if the noun bank lacks them. A null verb or place adds no requested-field obligation.

## Score decoded predictions

Provide a UTF-8 JSON array in held order. Preserve the raw text of each row. Each prediction requires text, subjects as a list of canonical labels, verb and place as exact strings or null, and abstain as a boolean. A model may supply extra metadata. The scorer accepts the noun bank's prompt or exact name slug. It performs no synonym search, parsing or image analysis. Keep the sibling `../legacyteacher/out/rows.jsonl` available. All scripts use the Python standard library.

```sh
python -B check.py
python -B test_score.py
python -B score.py path/to/input.json path/to/results.json
node verify.mjs
```

* All result rows and acceptable.json use zero-based indices. A missing alternative entry grants no approximate credit. Approximate subjects are keyed by slot. Actions and places have their own separate alternatives.
* The overall and by_type groups report exact, approximate-only, wrong and missing counts on requested fields. A nested group with zero requested fields has a null rate. `first`, `second` and `subject_slots` assess slot position. `subjects_ordered` requires all requested slots in order. `subjects_unordered` ignores order but cannot use one detection twice.
* `all_requested` needs the ordered subjects, action or relation, and place wherever specified. `whole_frame` additionally rejects unrequested slots or extra controls. This stricter measure can penalize a harmless default setting. `any_useful` is deliberately weak. A requested subject found anywhere, or one requested action or setting, suffices. A missing label never earns credit. `partial_only` counts useful responses that still miss at least one relaxed requirement. When several fields fail, a wrong value takes precedence over a missing value.
* The pairs group compares all emitted semantic fields, including unknown extras and abstentions. Stable mistakes are distinguished from joint correctness. A declared abstention suppresses other fields, with masked nonempty predictions listed. Only explicit abstention passes a negative control. An empty unflagged answer still fails and is separately distinguishable.

## Inspect images separately

For blinded review, label each render with the blind_id in the corresponding ratings CSV and keep the row key away from the first reader. Record visible subjects, actions, place, contact and depth in a working copy of the visual CSV before revealing the caption. Then use the ratings CSV to compare observations with the requested slots and ancillary details. Mark exact, approximate, wrong, absent or uncertain, and track contradiction separately. In particular, a car and a toad side by side fail the driving relation. An actor in a portrait or reflection must appear in that role. Use matching seeds and presentation across variants. Report human observations separately from semantic routing. The blank cards were created by cards.py. The scorer tests use synthetic predictions only. This package contains no model results.
