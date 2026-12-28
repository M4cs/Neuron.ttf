# Varlingua

This is a supervised spelling experiment for a finite OpenType dictionary. The optional integration file is **out/strict.json**, SHA-256 `bf5686ccf89f8de6e4a539f6abd12b3abbed7bf40a8c1d7d4b7a7a944b884db4`. It contains 2,062 noun spellings covering 742 existing zero-based noun IDs and 188 spellings for 11 existing actions. Keys use 5–14 lowercase ASCII letters. Each value has exactly one field, either `id` or `action`. The original 2,400-entry pilot out/aliases.json has ordinary-word conflicts and should stay out of integration.

The compiler can add these entries as low-priority whole-word substitutions. The classifier is trained and run offline. The font contains compiled decisions for those specific spellings. Unsupported tokens remain unsupported. No new objects, relations, visual details, model weights or dynamic guesses are added to the runtime.

## Data and separation

Positive training data comes from the single-word subset of Varwords strict and the single-word ACTS entries in the frozen varfree.py constant snapshot. Explicit legacy driving typos, ambiguous chopsticks and subject/control collisions are excluded. The existing optional WordNet family aliases are used only to protect existing vocabulary. Local WordNet 3.0 is used for negative controls and regular-word vetoes. There is no positive WordNet expansion in this experiment. No free-form sentence benchmark, held output or parser prediction is read. This was a single CPU process with one arithmetic thread.

prepare.py fixes the source digests and exact word sets before model fitting. Within each class it groups common stems, edit neighbors and recorded base forms, then withholds whole groups where another known spelling of the same label remains. The 285 root trials are spelling forms grouped under that rule. They are neither 285 distinct objects nor a test of completely new labels. The 183 inflection trials hold plural forms out while retaining a base. Training uses 1,845 clean single words and 11,693 synthetic variants. All 6,867 test spellings, all 11,040 output proposals and all training words are disjoint. Synthetic one-edit tests are selected to avoid ambiguous and existing words. This makes them easy for edit-distance baselines.

## What the model contributes

The multiclass passive-aggressive classifier uses 12,857 character features across 859 labels. It learns 2–4 character sequences, boundary marks, skip pairs and letters with inverse-frequency weighting. Four passes update the true class and strongest rival on a margin violation. The clean baseline uses the same optimizer without synthetic mistakes. Confidence combines the winning score, gap to the runner-up and proportion of represented features. These scores are uncalibrated.

| Held input | Count | Clean top choice correct | Augmented top choice correct | Confidence accepted | Correct when accepted |
|---|---:|---:|---:|---:|---:|
| Independent spelling families | 285 | 32 | 27 | 83 | 15 |
| Inflection with known base | 183 | 183 | 179 | 165 | 165 |
| One artificial edit | 1,800 | 1,687 | 1,728 | 1,658 | 1,642 |
| Two artificial edits | 700 | 528 | 588 | 491 | 477 |

Confidence by itself also accepted 433 of 694 neighboring real words, 218 of 1,000 unrelated real words, 150 of 1,000 pronounceable nonce words, 76 of 1,000 uniform random words and 93 of 205 ambiguous edits. The real-word controls are out of the accepted spellings. A few can denote a visually related concept. Treating every such match as an error is a conservative stress test.

The initial unique-edit guard while relying on WordNet alone retained 1,642 correct single edits but still misassigned one held root. The pilot proposed forms such as “bows” for bowls and “acing” for racing. The final filter rejects baseline dictionary words, an intentionally overinclusive morphological veto set of 384,334 strings, short tokens, changed first letters, redundant plurals and rivals within one insertion, deletion, adjacent swap or substitution over the whole alphabet. Selection rotates across label and spelling sources, caps the list, then independently checks every chosen output against the generating label. All 2,250 match. Single-label construction supplies most of that agreement.

The source-only ablation in policy.py rechecks the strict filters without the existing alias registry and with no held class labels in the conflict screen. The same conservative rules alone correctly retained 776 of 1,800 single edits. With the learned confidence and class check they retained 738. Both rejected the other positive groups and all 3,899 negative controls. These results favor deterministic rules on this panel. There is no demonstrated semantic benefit from the learned score. New alternate names remain a weakness. The test of this pre-cap policy measures candidate selection only. The actual finite export contains zero held test strings by construction.

## GSUB proof and reproduction

The 56,404-byte out/Proof.ttf is a routing fixture with blank glyphs and 44,256 bytes of GSUB. It marks lowercase token boundaries and ligates only whole matching spellings. HarfBuzz 15.0.0 correctly routed every standalone alias and both copies in every punctuation-delimited repetition. It produced no label for 4,500 prefixed or suffixed variants, 8,592 existing or reserved terms, or 6,867 disjoint test terms. The proof checks semantic glyph IDs only. It contains no image renderer and does not predict incremental bytes, speed, or compatibility in the complete font.

Use the sibling varwords outputs, atlas/data/wordnet.zip, the frozen source.json, Python 3.11, NumPy 1.26.4, fontTools 4.69.1 and uharfbuzz 0.57.0. If the frozen snapshot is absent, prepare.py can extract the constants statically from a matching latent/varfree.py. Training checkpoints use zlib-compressed row-major little-endian float32 classifier weights followed by feature weights. Rebuilding here reproduced all output digests. Other numerical backends can change floating-point results.

```sh
python -B prepare.py
python -B model.py
python -B rank.py
python -B strict.py
python -B policy.py
python -B smoke.py
node verify.mjs
```

See freeze.json for dataset hashes, out/report.json for the per-group classifier and pilot diagnostics, out/strict-report.json for final filters, out/strict-evidence.jsonl for selected spelling sources, out/policy.json for the matched baseline, and out/proof.json for the shaping test. Preserve the included WordNet and Fluent notices with derived distributions.
