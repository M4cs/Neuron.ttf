# Neuron training illustrations and prompt vocabulary

Run these programs from `diffusion/expand`. All builds use local data. No script
here calls a translation service, image generator or hosted model.

The 1,950 base subjects have stable, zero-based IDs. The first 1,099 come from
Atlas in their original order. We added 669 original vector designs and 182 more
Microsoft Fluent flat illustrations. The first two additions are
`convertible` (1099) and `toad` (1100). The word "car" still requests
`automobile`. The engine can choose the open-top pose for a driving scene.
Interaction poses from `actions.mjs` are a separate extension.

A training target is a square array of palette indices. Zero denotes transparent
pixels. The other indices refer to the target's RGB palette. Artwork and
palettes supply training examples. The engine handles learning, projection,
denoising, font compilation and rendering separately. Vocabulary tests below
measure the requested labels. Inspect rendered model output separately to judge
fidelity.

## Sources and redistribution

Keep both full license texts with distributions of the derived data.

* **Microsoft Fluent UI Emoji, flat style.** Copyright Microsoft Corporation,
  [MIT license](https://github.com/microsoft/fluentui-emoji/blob/main/LICENSE).
  The verbatim notice is in [data/Fluent-LICENSE.txt](data/Fluent-LICENSE.txt).
  We use the static [Iconify package version 1.2.6](https://registry.npmjs.org/@iconify-json/fluent-emoji-flat/-/fluent-emoji-flat-1.2.6.tgz).
  The pinned archive SHA-256 is
  `7d064769dee690815f823bc5bcc511d957198caf9f5edd8dd9c1aa48a6aeb175`.
  [data/fluent-selection.txt](data/fluent-selection.txt) lists the supplemental
  keys. [out/inventory.json](out/inventory.json) records the source for each
  added target. To regenerate [data/fluent-extra.json](data/fluent-extra.json),
  place the original archive at
  `../atlas/data/iconify-json-fluent-emoji-flat-1.2.6.tgz` and run
  `python import_fluent.py`, or pass the path as a positional argument.
  The importer verifies the archive and reads only `package/icons.json` and
  `package/metadata.json`. Standard builds can use the included static subset.
* **Princeton WordNet 3.0.** Copyright 2006 by Princeton University.
  [Terms from Princeton](https://wordnet.princeton.edu/license-and-commercial-use)
  are reproduced in [data/WordNet-LICENSE.txt](data/WordNet-LICENSE.txt).
  Preserve the complete notice and disclaimer. The offline dictionary is
  [the NLTK WordNet 3.0 archive](https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip).
  The pinned SHA-256 is
  `cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59`.
  Place it at `../atlas/data/wordnet.zip` or give `--wordnet PATH` to the
  three dictionary builders. No NLTK runtime or network access is needed.
  The builders use noun senses, parent and member links, place names,
  parts of speech and inflection exceptions. WordNet supplies terminology.
  Decisions about visual substitutes are ours.
* **IANA time zone database.** [data/iso3166.tab](data/iso3166.tab) and
  [data/zone.tab](data/zone.tab) are unmodified public-domain tables copied
  from `pytz/zoneinfo/` in [pytz 2025.2](https://pypi.org/project/pytz/2025.2/).
  Each file contains its original public-domain statement and provenance.
  To refresh the pinned input, copy those two static files from that release
  without executing package code. `domains.py` checks their SHA-256 values
  after normalizing line endings. Only country and zone identifiers are used.
* Original drawings are the procedural vector paths in the subject modules.
  The JavaScript baker uses `@resvg/resvg-js` 2.6.2 as a development tool.
  The compiler does not need to include the rasterizer in a font.
  Multilingual phrases, reviewed domain analogues, spelling rules and
  evaluation prompts were authored for this project.

## Rebuild

Use Node.js with the repository's JavaScript dependencies installed and
Python 3.10 or newer. The base builds require the Atlas exports
`../atlas/out/vocab.json` and `../atlas/out/shapes.json`.

```sh
node bake.mjs
node bake.mjs --hd
python build.py
python build.py --hd --extra-only
python fallback.py
python locales.py
python domains.py
python tests.py
```

The two baking steps write intermediate `out/drawings.json` and
`out/drawings84.json`. `build.py` writes the 48×48 corpus and vocabulary.
`--hd --extra-only` writes only the 851 additional 84×84 targets to
`out/extra84.json`. For the complete high-resolution corpus, supply
`../ultra/corpus/shapes.json` and run `python build.py --hd`. The high-resolution
export checks that its IDs match the standard build. For a smaller experiment,
use `python build.py --count 1700 --out check/small`. The optional dictionaries
and snapshot tests assume the full release order.

`locales.py` reads the relation names directly from
`../engine/relations.mjs`. `domains.py` also checks camera phrases and the
aliases in `../scenic/settings.json` and `../scenic/supplement.json`.
This prevents an extra name from taking priority over an existing scene.
All generated JSON files use sorted keys. Each summary reports counts and
the digest of its corresponding vocabulary.

## Reading the dictionaries

Each spelling maps to `[code, rank]`. A code is a kind followed by a zero-based
index in the corresponding source list. Common kinds include `o` for subjects,
`s` for scenes, `l` for lighting, `c` for colors and `r` for relations.
The engine maps names to the actual model order. Rank records the kind of
evidence used to suggest a label. It is not a calibrated probability.

| File | Entries | Interpretation |
| --- | ---: | --- |
| `out/vocab.json`, field `words` | 35,333 | 4,538 direct names, 3,733 close aliases and 27,062 broader mappings |
| `out/fallback.json` | 120,673 | 108,784 candidate misspellings and 11,889 other terms |
| `out/domain-words.json` | 3,951 | Additional terms for 511 existing labels |
| `out/languages.json`, field `shared` | 4,046 | Distinct forms available without an explicit language marker |
| `out/languages.json`, field `locales` | 5,884 | Language-specific forms, including the shared terms and repeated spellings |

Counts describe accepted forms. Several words can request the same image.
The engine can omit unavailable classes and very short approximations.
Unrecognized text can be ignored. Specific language markers and an English
first pass help with ambiguous words. Rare nouns can select a visually related
class, which can still be a poor match.

The primary dictionary uses ranks 0, 1 and 2. The optional late pass uses
rank 3 for additional strong aliases, rank 4 for close relatives and common
spelling errors, rank 5 for wider substitutes or less certain spellings and
rank 6 for weak associations. The engine suppresses rank 6 when an explicit
subject, setting, lighting or color is present. To audit spellings separately,
use `python fallback.py --no-typos --out check/no-typos`. Complete local
reports are written to `check/` by the dictionary builders.

The six supplemental domains comprise 909 animal names, 402 symbols,
622 hobby terms, 686 food terms, 620 people or roles and 712 geographic terms.
[out/domains.json](out/domains.json) preserves those groups.
[data/domains.txt](data/domains.txt) uses `+` for a proposed plural and
`@` for a bounded WordNet family. Each build filters collisions with the core,
fallback and all five language packs. Of the added terms, 500 are genus names
whose known animal members all lead to one design. Country cues usually select
a regional globe under rank 6. They do not produce portraits of residents or
a faithful picture of a named place. The local `check/domains-audit.json` maps
each supplemental term to the rule and dictionary offset that supplied it.

## Language controls

Use a marker at the beginning of a prompt to select a dictionary. For example,
`langes un sapo azul conduciendo un coche rojo` requests a blue toad driving
a red car. The markers are `langes`, `langfr`, `langit`, `langpt` and
`langde` for Spanish, French, Italian, Portuguese and German respectively.
The explicit dictionary includes common articles and other ignorable words.
Unrecognized parts can still use English. The font handles selected
postpositive color words in the four Romance languages. German colors use
ordinary adjective order. Size words can pass through quantity handling, but
do not currently change the scale of an object.

`languages.mjs` builds the substitutions used by the engine. It expands a few
special Latin characters, applies marked locale phrases, allows English core
and fallback matching, then tries unambiguous shared aliases. After filler
removal, a trailing color can move in front of its noun. These are bounded
word and phrase rules. Arbitrary translations and open-ended descriptions may
lose meaning.

## Verification

`python tests.py` checks snapshot digests, inherited IDs, source notices,
palette ranges, distinct target arrays, dictionary references and collisions.
`python tests.py --benchmark` measures synthetic one-word spelling errors.
Install Pillow and NumPy for optional target contact sheets, then run
`python sheets.py 0 14 --src out/drawings84.json --name details`.

For raw dictionary checks, install `uharfbuzz` and use the repository's glyph
builder and Atlas word parser.

```sh
node probe.mjs
python probe.py
node probe.mjs --fallback
python probe.py --mode fallback
node probe.mjs --overlay
python probe.py --mode combined
```

The overlay checks individual terms only. The production grammar keeps core and
fallback in separate passes. For checks against a compiled engine parser,
provide a directory with `Parser.ttf`, `Parser.json` and `vocab.json`.
The parser helper also imports NumPy.

```sh
python check_languages.py MODEL_OUTPUT --domains
python score.py MODEL_OUTPUT --out check/score.json
```

Omit `--domains` when testing a build without the extra domain dictionary.
Adding `--english PRIOR_OUTPUT` requests strict equality for every previous
English term. This is useful when comparing builds where only the language
pack changed. The check compares the first 11 conditioning values to support
the earlier header without camera framing.

`score.py` uses the separately frozen `check/holdout-labels.json` unless
another benchmark is passed with `--gold`. The 179 authored cases include
154 concrete requests, 21 flagged positive cases and four negative controls.
Only explicit subjects, settings and lighting count. A role-specific rendering
can count as its underlying subject. Automatic scenery does not earn credit.
The report distinguishes primary matches from accepted substitutes. These
cases measure label selection on a small authored sample. They provide no
estimate of general user satisfaction or visual quality.
