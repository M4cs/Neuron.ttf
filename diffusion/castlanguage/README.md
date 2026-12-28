# Neuron.ttf Cast · Six actions

Open `sense/Neuron-Cast-Verbs.html` or the same file at the root of the portable ZIP. The six editable cards are actual font runs. **Show text** reveals each whole line. Keep the bar, 3,073 random characters and period when changing words. The labels continue to describe the starting examples. Reload to reset.

The original selector handles its authored spellings first. When a phrase is unmatched, the font restores leftover word tokens, interprets inflections and resolves verb and target roles using learned decisions. For example, “a purple fox plays a piano” and “a purple fox plays a guitar” produce different actions. “a purple fox plays” and “a purple fox plays the violin” abstain. All four cases were checked at every PLAY setting. Unknown text may show a blank scene or the wrong action.

## Learning and evaluation

The lexical classifier uses WordNet-derived features with a kernel ridge fit, sense pooling and global thresholds selected on a 60-family calibration panel. The supervised resource contains 122 verb roots and 94 noun roots. Unsupervised lexical information can include the test verbs. The compiler maps 19,140 word forms to 8,313 stems, 695 ending tables, 163 roles and 71 decision rows. Authored grammar constrains input order, articles, modifiers and the six existing visual actions. No new visual poses were trained.

On the reserved 60-family positive panel, base Cast interpreted none and the new selector got 29, abstaining on the other 31. Performance by action was 6/10 driving, 1/10 keyboard, 7/10 fishing, 5/10 flying, 7/10 reading and 3/10 guitar. On the corresponding 60 controls it accepted four incorrectly, “refuels a vehicle”, “locks a car”, “unhooks a fish” and “orders a book”. A numerical noun-only strategy got 58 positive cases and falsely accepted 59 controls. A verb-only strategy got 20 positives and falsely accepted five controls. These small, hand-authored panels include some wording seen during earlier research.

All 36 familiar-root paraphrases succeeded. The model abstained on 23/24 conflicting inputs, all 12 mixed or negated clauses, all 12 malformed examples and all 10,000 generated nonce words. “Steers a ship” incorrectly routed to driving. The example cards highlight selected successes.

## Native proof

The original and modified selectors agreed on both conditioning IDs for every one of 1,995,000 original spellings with one seed per spelling. The 792 experimental text lines matched the numerical reader. At all nine stages, 249 accepted lines matched 3,442,176 latent IDs and 55,074,816 rendered sites. The other 543 lines painted no color symbols at stages 0, 4 and 8. `selection.bin` stores native selector IDs. `trace.u16.zlib` stores raw accepted trace glyph IDs. Formats and digests are in `scores.json` and `images.json`.

The proof matched 761,856 cell centers in Chrome with JavaScript disabled and Firefox on the script-free page. The full TTF weighs 43,510,992 bytes, up 245,700 bytes from Cast. WOFF2 weighs 5,362,708 bytes. Fit and compilation repeated byte-for-byte. The frozen SHA-256 is `3b5930a3353e8be648d73f7d35810cc34b9b88c19c50d59593009119cc478820`.

## Reproduce

Run from the project’s `diffusion/castlanguage` directory using Node 22.22.0 and Python 3.13 with NumPy, SciPy, FontTools, Brotli, uharfbuzz, Pillow, Playwright, websockets, installed Chrome and Firefox. Keep `../latent/detail/cast`, `../latent` compiler modules, `../phraselearn/lexdb.py`, `../atlas/data/wordnet.zip`, `../latentweb`, `../web` and `../../qa` available. The frozen loader uses the two compiler snapshots in memory without writing to shared code. Keep files byte-exact.

```powershell
python learn.py sense
node --max-old-space-size=6200 compile.mjs sense
python audit.py sense
python score.py canonical sense
python score.py evaluate sense
python score.py images sense
python pack.py sense
python proof.py chrome sense
python proof.py firefox sense
python archive.py
```

The portable demo, code-only source and evidence archives live in `release`. The original Cast fonts and Wide are separate, unchanged releases.
