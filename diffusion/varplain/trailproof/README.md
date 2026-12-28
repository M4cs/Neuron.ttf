# Trail • offline font proof

Open the generated `vartrail/index.html` for 192 × 128 or `vartrail96/index.html` for 96 × 64 directly from disk. Keep each HTML file beside its unchanged `Neuron.ttf`, the combined `inputs.txt` and the `inputs` folder. Both pages use a relative font URL. The only active controls are native HTML radio buttons and a checkbox. CSS changes the PLAY step and switches the same line between Neuron and a text font.

The six lines are identical between the two editions. Each carries a prompt, a pipe, a deterministic 12,289-character tape and a final period. Individual downloads contain exactly that line. The combined file separates lines with LF and also ends in LF.

| Input | Seed | Characters |
|---|---:|---:|
| a wizard eating a blackberry | 107 | 12,319 |
| a cat throwing three balls | 107 | 12,317 |
| a pelican riding a bicycle in a rainbow valley | 0 | 12,337 |
| a rabbit riding a unicorn | 3 | 12,316 |
| a fox reading a book | 107 | 12,311 |
| a blue toad driving a car | 1 | 12,316 |

## Results

The [compact receipt](receipts.json) records the TTF, HTML, input and per-stage SHA-256 digests for the frozen exports. It also records the hashes of the complete browser reports stored beside the local packages. Chrome 159.0.8154.113 and Firefox 162.0.2 ran headlessly on Windows with page scripting disabled, device pixel ratio 1 and direct file URLs.

| Check | 192 × 128 | 96 × 64 |
|---|---:|---:|
| Unchanged TTF bytes | 82,653,444 | 82,625,960 |
| HarfBuzz frames matching CPU inference | 54 | 54 |
| Native image cells | 1,327,104 | 331,776 |
| Full browser image comparisons | 216 | 216 |
| Display pixels compared | 53,084,160 | 53,084,160 |
| Mismatches | 0 | 0 |
| Text selections and exact restorations | 24 | 24 |

Each browser exercised steps 0 through 8 for every prompt at 768 × 512 and 384 × 256 display sizes. The checker compared all displayed RGB pixels to integer replications of the native output, then compared panel hashes across browsers. The two sizes used 1440 × 1040 and 408 × 1312 viewports. Fifteen additional viewport widths from 320 to 1440 were checked for control clipping and horizontal page overflow.

The browser probes use external automation to click controls, read selected text and inspect styles and text-node identity. The page itself contains no scripts or image payloads. The checks verified rendered content, the exact selectable text and restoration, without accessing the clipboard. This is a compatibility and parity test for these inputs and display sizes. It does not assess prompt understanding or visual quality. Mobile hardware, fractional device ratios and other browser versions are outside the test.

## Reproduce

Run from `varplain` using the research checkout and dependencies listed in the [parent instructions](../README.md). The browser runs require the installed Chrome and Firefox builds. The collector needs only the Python standard library and the local exports. Use an alternate root for a new run if you need to keep an existing local proof intact.

~~~powershell
$env:VARPLAIN_ROOT = 'E:/Glyphs/Neuron-Research/plain'
foreach ($model in @('vartrail','vartrail96')) {
    python -B build.py --cases trail --model $model
    if ($LASTEXITCODE -ne 0) { throw "Build failed for $model" }
    python -B test.py --cases trail --model $model
    if ($LASTEXITCODE -ne 0) { throw "Integrity check failed for $model" }
    python -B verify.py --cases trail --model $model --browser both
    if ($LASTEXITCODE -ne 0) { throw "Browser check failed for $model" }
}
python -B trailproof/collect.py $env:VARPLAIN_ROOT
~~~

The Windows default root for Trail is the path shown above. Each model gets its own folder. Large screenshots and raw diagnostics live under `_checks/<model>`, with temporary browser profiles under `_profiles`. The source allowlist excludes these outputs. To test existing packages against the archived receipts without loading the model exports, use the following commands.

~~~powershell
python -B test.py --cases trail --out "$env:VARPLAIN_ROOT/vartrail"
python -B test.py --cases trail --out "$env:VARPLAIN_ROOT/vartrail96"
python -B test.py
~~~

The last command checks the original Student proof. Selection of the Trail case set never changes the earlier Student page or model. Generated runtime artifacts and their license notices stay separate from the source package.
