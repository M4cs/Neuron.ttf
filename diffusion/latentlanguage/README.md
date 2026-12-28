# Neuron.ttf predicate experiment

Open `pooled2/Neuron-Predicates.html` for four editable font runs and CSS step controls. This file embeds the model. There is no script. Edit the words before the bar under **Show text**, keeping the bar, 3,073 noise digits and final period. The four printed captions stay fixed when you change the underlying text. A rejected input has no colored glyphs.

The compiler adds a learned predicate reader to the 192 × 128 context model. It recognizes additional ways to ask for fishing, flight, reading or guitar playing. It adds no new poses. The original phrase and setting selectors run first. For unmatched predicates, GSUB consumes the actor, segments word endings, reduces stems to learned states, combines verb and noun cues, then activates the existing sampler on a successful parse. An unmatched prefix blocks rendering.

Only the numerical training step reads Princeton WordNet. A ridge classifier learns semantic emissions from 110 labeled verb roots and 74 target roots. The second variant evaluates lexical senses separately and uses noun ancestors and domain likelihoods to improve conditional decisions. Its 17,748 recognized word forms use 7,882 stems, 473 shared ending tables and 33 distinct verb decision rows. The lexicon and syntax are finite. Unlabeled WordNet information can include held-out verbs. The test measures generalization beyond supervised families within this representation.

## What worked

Both fonts preserved the two native selector fields for all 331,650 existing spellings with one scheduled seed per spelling. The compiled language program adds 18 GSUB passes, 19 lookups and 743 glyphs in the second variant. The TTF grew by 188,136 bytes to 39,195,428 bytes. Verified WOFF2 transport grew by 53,020 bytes to 4,390,740 bytes. A complete repeat fit and compilation produced the same model.json and TTF. The TTF SHA-256 is `d2c9f3f44ce2ea5c7b0058082110f7d168a65a00d89cddc415202c5543de1c7b`.

| Panel | Original | Primary | Sense pooling |
| --- | ---: | ---: | ---: |
| First 40 unfamiliar verb families | 0 | 11 | 17 |
| Familiar roots with new inflections or phrases, 24 | 0 | 21 | 24 |
| First 40 controls rejected | 40 | 40 | 40 |
| Explicit malformed prompts rejected, 10 | 10 | 10 | 10 |
| Fresh 24 verb families | 0 | 12 | 15 |
| Fresh 24 controls rejected | 24 | 24 | 22 |

The first panel informed the second model. Both models and the 48-family follow-up were frozen before scoring that follow-up. Neither classified any of 5,000 seeded nonsense strings. The second model incorrectly mapped “unhooks a fish” to fishing and “ties a string” to playing guitar. It abstained on nine fresh intended examples, including “circles in the air” and “invents a melody”. These small hand-written tests are not estimates for ordinary English.

A numerical last-noun-only check got 23 of 24 new positives but falsely accepted every fresh control. A first-word-only check got 12 positives and rejected 22 controls. The joint model got 15 and rejected 22. The same native input “the purple fox practices a poem by the canal at dawn” selects reading. Changing only “poem” to “song” selects guitar. Both matched every PLAY stage of the corresponding original-font prompts. “The purple fox practices” in lowercase without an object abstains.

Across three actor and setting variants per panel item, 174 recognized lines matched all 2,405,376 latent codes and 38,486,016 decoded pixels against the corresponding numerical sampler across nine stages. This includes misclassified controls compared with their chosen actions. The remaining 312 produced no color glyphs at PLAY 8. Chrome with scripts disabled and Firefox on the script-free page matched 516,096 total center samples. The browser examples are selected successes.

## Reproduce

Use the project tree with `../latent`, `../latentweb`, `../phraselearn/lexdb.py`, `../atlas/data/wordnet.zip`, `../web` and `../../qa` available. The compiler uses Node module hooks, tested with Node 22.22.0. Use Python with NumPy, SciPy, uharfbuzz, FontTools, Brotli, Pillow, Playwright and websockets. Keep the frozen compiler snapshots byte-exact. The hooks put the archived compiler source into the current process and leave shared files unchanged.

```powershell
python fit.py
node compile.mjs primary
python fit.py --out=pooled2 --senses
node compile.mjs pooled2
foreach ($name in 'primary','pooled2') {
    python evaluate.py evaluate $name
    python evaluate.py canonical $name
    python evaluate.py fresh $name
    python evaluate.py images $name
    python pack.py $name
}
python cues.py
python proof.py chrome
python proof.py firefox
python archive.py
```

The archived `weights.npz` files contain fitted coefficients. The semantic feature reader, fit labels and compiler regenerate the complete lookup data. Browser proofs require installed Chrome and Firefox. Only explicitly listed artifacts enter the archives. Preserve `WordNet-LICENSE.txt` alongside every copy of the derived fonts and tables.
