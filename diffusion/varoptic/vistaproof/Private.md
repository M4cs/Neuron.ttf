# Vista private offline collection

Use the [local Vista proof environment](README.md). Run in this directory, with the parent workspace's Python packages on PYTHONPATH. Keep the camera and layers directories on the same E drive. All model, browser, extraction and checksum artifacts stay there. Nothing is published.

~~~powershell
python -B privatekit.py
python -B kit_check.py
~~~

The first command requires verified Vista release outputs, the two earlier editors, and the three-resolution proof. It refuses to replace an existing home page. A ZIP that already exists must match every expected member and hash. To refresh this generated page after adding a later verified editor under camera/lumen, use the following command, replacing the example key with its directory name.

~~~powershell
python -B privatekit.py --refresh-owned --newer next-edition
python -B kit_check.py
~~~

The extra link is optional. A refresh requires the generated marker and prior exact digest, and never adds files to an existing ZIP. Preserve the receipts at camera/lumen/vista/plain/checks/local-kit. Only use the newly generated home after checking that verified.json matches kit.json for both the index and the ZIP. The archive and its checksum manifest cover Vista alone.

## Verification scope

- The builder matches the original editor and embedded font and licenses against the verified native and two-browser script-free receipts. It also verifies the three-resolution package.
- All 127 displayed example frames are rechecked against fresh native shaping, a numerical reference and the exact image region in each contact sheet. The home page contains eight small static previews and no scripts. It uses relative links except for the three-resolution page, which needs a local file URL outside the camera directory to work through the Windows junction.
- The ZIP whitelist leaves the editor intact with its own embedded font. The script-free page uses one separate TTF. It has the three original notices, a combined input text file and each individual input required by the proof links. The package contains no saved rendered frames, source photographs, checkpoints, teacher files, system paths or browser receipts. Attribution URLs in the original notices and editor are preserved.
- The verifier checks all 27 file digests against their originals and the manifest. It extracts into a disposable directory with spaces in its path. The offline browser checks exercise both local entry points and the extracted 19-subject proof in Chrome and Firefox with scripts off. They compare every final frame and the first subject at steps 0 and 8 to the verified fourfold display raster, and confirm the text toggle preserves the same node. They also check the Chrome ZIP download bytes and exercise the enabled editor offline in Firefox with two seed inputs, its text toggle and its script-free footer link. The exhaustive earlier 17-step comparisons remain in the source proof receipts.

## Read-only references

The local editor and its files are under camera/lumen/vista. The three-resolution proof is layers/vista/tiers/index.html. Earlier editors are camera/lumen/twilight/demo.html and camera/lens/demo.html. Generated entry points are camera/index.html and camera/downloads/Neuron-Vista-local.zip. The launcher is machine-local. Only the ZIP is portable.

## Solis

Use the same dependency setup, in a separate process with NEURON_KIT set to solis. This edition has its own camera/solis.html, camera/downloads/Neuron-Solis-local.zip and camera/lumen/solis/plain/checks/local-kit. It leaves the previously generated Vista files alone. The commands below reproduce Solis from the existing frozen source, including the two desktop browser checks. The final pair of commands requires the matching independent comparison, eleven seed sheets, native gallery and completed interactive editor.

~~~powershell
$env:NEURON_KIT = 'solis'
python -B vista.py solis
python -B packageproof.py solis
python -B verify.py solis --mode full
python -B audit.py solis --mode full
python -B editor.py solis
python -B layers.py solis --cards 0 1 2 3 4 5 --browser both --mode full
python -B layers.py solis --audit --mode full
python -B alignment.py solis
python -B privatekit.py
python -B kit_check.py
~~~

For this edition the navigation contains 12 original previews selected from the 191 frames in the 15-example gallery and eleven 16-seed sheets. The builder checks the 32 frames in comparisons/solis-vista/changes0.png against both models using the same eight seeds per pet. It verifies the extended Commons notice, including all earlier records. The local ZIP smoke test also exercises the editor with scripts enabled in both Chrome and Firefox. The browser harness skips the older Lens and Twilight editors for this edition. Only use --refresh-owned for the edition you intend to update.
