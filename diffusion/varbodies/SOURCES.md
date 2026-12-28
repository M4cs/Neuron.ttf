# Source record

The [verified manifest](sources.json) records the historical Stable file hashes, the approved teacher ledger and weights, and the two license hashes. The full notices are carried unmodified. Preserve them with derived distributions.

* Eight selected animal portraits derive from Microsoft Fluent UI Emoji Flat, copyright Microsoft Corporation. The pinned input is the local Iconify Fluent Emoji Flat 1.2.6 archive. See [the Microsoft MIT notice](notices/Fluent-LICENSE.txt).
* Twenty-four originate in the project's Studio expansion artwork. This private experiment grants no new license.
* Princeton WordNet 3.0 contributed vocabulary to the legacy project. See [the Princeton notice and disclaimer](notices/WordNet-LICENSE.txt).
* The background, code and actor probes do not use city or geographical lookup tables. The project website, debugger, lettering and other bundled apps are outside this helper.

## Local lineage

The Stable root is `~/glyphs/Neuron.ttf/diffusion` or the path in `LEGACY_DIFFUSION`. The historical manifests refer to that root. In particular, the older working copies under this research tree can differ. Follow Stable's `expand/SOURCES.md` for the original upstream data declarations.

[The audit](lineage.py) validates 12 Stable digests recorded by `../legacyteacher/audit.json`, including the original Ultra font and parser, vocabulary and illustration archives. It checks all 1,091 source names and source illustration digests, matching the 550 Fluent and 541 Studio records to the approved inventory. It checks each notice across Stable's atlas and expansion, the approved teacher and this folder. It then links the supervised foreground digest from `../legacyteacher/out/manifest.json` to `../latent/detail/vardata/nouns/noun.json`, the trained weights and the lexicon. This is a reproducibility check.

The original teacher voted across ten Ultra samples per noun. The trained concept field saw all 1,091 corresponding modes. The old family partition in [landmarks.json](landmarks.json) relates to an earlier motif experiment, so it supplies no unseen test for this projection. Each `sample84SHA256` is the digest of the serialized original 84-grid illustration. The [QA script](qa.py) reads face coordinates and directions from `../wondercast/out2x/rows.jsonl` only. Generation reads the trained checkpoint and lexicon through [field.py](field.py) or accepts a supplied neural field through [place](__init__.py). Neither generation route reads a source illustration or teacher target.

## Selected fields

Field ID is zero-based. Ultra ID is one-based. Natural prompt names below are the exact keys for the helper.

| Prompt | Field ID | Ultra ID | Source |
|---|---:|---:|---|
| bear | 61 | 87 | Fluent |
| hamster | 111 | 143 | Fluent |
| koala | 122 | 155 | Fluent |
| lion | 126 | 159 | Fluent |
| panda | 144 | 179 | Fluent |
| polar bear | 150 | 188 | Fluent |
| raccoon | 154 | 193 | Fluent |
| wolf | 188 | 232 | Fluent |
| axolotl | 572 | 1141 | Studio |
| guinea pig | 573 | 1142 | Studio |
| squirrel | 574 | 1143 | Studio |
| lemur | 575 | 1144 | Studio |
| corgi | 576 | 1145 | Studio |
| husky | 578 | 1147 | Studio |
| pug | 579 | 1148 | Studio |
| golden retriever | 580 | 1149 | Studio |
| calico cat | 582 | 1151 | Studio |
| panther | 583 | 1152 | Studio |
| chinchilla | 677 | 1281 | Studio |
| flying squirrel | 678 | 1282 | Studio |
| meerkat | 681 | 1285 | Studio |
| wombat | 683 | 1287 | Studio |
| hyena | 689 | 1293 | Studio |
| warthog | 690 | 1294 | Studio |
| chimpanzee | 695 | 1299 | Studio |
| fennec fox | 697 | 1301 | Studio |
| dalmatian | 703 | 1307 | Studio |
| border collie | 705 | 1309 | Studio |
| french bulldog | 709 | 1313 | Studio |
| tuxedo cat | 719 | 1323 | Studio |
| snow leopard | 725 | 1329 | Studio |
| cheetah | 726 | 1330 | Studio |
