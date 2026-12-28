# Varwords

Build-time English noun aliases for the 1,091 frozen foreground labels in `../legacyteacher/out/rows.jsonl`. All indices are zero-based. A new spelling points to existing artwork. Neither an exact lookup nor a taxonomic path supplies new visual detail.

## Files

* `out/ordered.json` is the recommended integration order, 5,577 pairs of phrase and ID. The first 1,091 are canonical, followed by 75 existing approved terms, 1,934 additional reviewed nouns or variants and 2,477 inflections. `out/strict.json` is the equivalent dictionary.
* `out/extended.json` appends 2,754 opt-in family approximations. `aliases.json` in that directory is the equivalent dictionary. `inferred.json` includes only additions. Of these, 1,727 have a first noun sense in WordNet 3.0 with a reviewed route or a matching nominal head. Another 1,027 are their inflections. There are 202 destination labels in this extension. `out/rows.jsonl` records each phrase, target, status, spelling basis and any noun offsets.
* Names use one to four words of lowercase ASCII separated by single spaces. The maximum is 28 characters. Leading articles are excluded. The canonical flower name “lily of the valley” retains its internal article. Whole-token boundaries, longest valid phrases and precedence for actions, settings and colors are important. This package performs no runtime routing.

## Evidence and limits

The Ultra metadata contains 28,392 object spellings landing on these designs. The 64-caption audit in legacycoverage/lexical.jsonl contributes 39 distinct matching object terms. Both lists retain 37. “A robot” and “dragon flying” require article or verb handling outside the noun dictionary. Of the 5,577 strict forms, 4,291 reproduce prior Ultra spellings and labels, 79 choose a different label, and 1,207 are absent from its selected direct vocabulary. The build keeps the already accepted eyeglasses label over an accidental plural of eyeglass. It omits 35 conflicting existing non-object controls. The extension rejects 547 conflicting or ambiguous graph routes. The WordNet frog/toad merge has a narrow explicit toad suffix correction. Inferred subtypes still depict generic parents and can fail on specialized colors, proportions or senses. Inspection of the prior catalog and manual curation informed the lists. No statistical model or external API assigns scores.

A native HarfBuzz replay of the old Ultra Parser.ttf produced an exact single-target control vector for all 5,828 terms of the two lists that agree with the released direct metadata. Across all 8,331 terms it returned 6,258 exact, 721 with additional controls, 1,057 other or partial labels and 295 blank. See `out/legacy.json`. The old parser is only a reference. It includes subjects outside this selection and fallback logic.

The frozen 93 positives and 156 negatives are development checks of whole dictionary keys. They were written after inspecting the source catalog, prior to these spelling lists. Both tiers passed 92 positives. “Sports car” was withheld given ambiguous racing car versus roadster. Strict accepted no negative keys. Extended accepted “apple pie” as pie and “goat cheese” as cheese. These are broader visual approximations. A real parser may process words separately. Dictionary hits cannot quantify end-to-end recognition, visual fidelity or unseen-sentence generalization.

## Reproduction

Run from this directory. Use the frozen legacycoverage, legacyteacher, atlas and research inputs in place. The default read-only release is ~/glyphs/Neuron.ttf/diffusion. Set LEGACY_DIFFUSION for a matching relocated snapshot. Python 3.11 builds lexical tables with the standard library. The optional native baseline also needs NumPy and uharfbuzz. Node verifies file digests.

```sh
python -B source.py
python -B first.py
python -B build.py
python -B baseline.py
node verify.mjs
```

Distribute both bundled notices with derived work, including compiled variants. The WordNet archive remains in the project data tree. See freeze.json, out/results.json and out/legacy.json for source digests. No release files are changed.
