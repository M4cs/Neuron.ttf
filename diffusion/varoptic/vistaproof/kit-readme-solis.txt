NEURON.TTF  /  SOLIS
An offline photo study by Max Bridgland
Private research copy

GET STARTED
Extract the entire folder first. Open demo.html in a current desktop
Chrome or Firefox browser. No installation, account, local server or
internet connection is needed. Keep the plain folder beside demo.html.

The editor uses JavaScript to prepare text and change font settings.
Choose Browse subjects to see the vocabulary. Try "a dog"
and seed 13. Select Generate, then Replay. Show text reveals the same
string without the font. Copy full text preserves that exact input.

TRY IT WITH JAVASCRIPT DISABLED
Open plain/index.html directly. Pick a subject, choose a step from
0 to 16 and switch to the text view. CSS controls the font's PLAY
axis. The page uses the adjacent plain/Solis.ttf file. If a managed
browser blocks local fonts, try the self-contained editor.

WHAT THE FONT DOES
The text contains a prompt, a vertical bar, 12,296 noise characters
and a final period. A seed makes this noise repeatable. The font
maps a bounded vocabulary to learned patterns and samples a small
latent representation over 16 steps. It draws the result in color
at 192 by 128 pixels. Earlier training used a larger diffusion model.
Only the smaller student runs in the font. There are 19 subject
families. Unrecognized words may have no visible effect.

Solis keeps 14 subject families from Vista. A focused training pass
updated dogs, cats, birds, cars and butterflies. The Commons file
includes 6,463 source records spanning both rounds of training.

FILES
demo.html              Editor with embedded font and credits
plain/index.html       Script-free proof with 19 exact examples
plain/Solis.ttf        Separate font required by the script-free proof
plain/inputs.txt       All 19 input strings, one line per case
plain/inputs/          Each input as a separate text file
SHA256SUMS.txt         SHA-256 for every other file, by relative name

For a manual integrity check, compare a file's SHA-256 against the
entry in SHA256SUMS.txt. In PowerShell, run this from this folder.

  Get-FileHash -Algorithm SHA256 .\plain\Solis.ttf

On systems with sha256sum, check every file from this folder with

  sha256sum -c SHA256SUMS.txt

CREDITS AND LICENSE INFORMATION
Keep these unmodified notices with the package. Links in the notices
and the editor's attribution are citations. Offline playback does not
need them to be opened.

plain/TF-FLOWERS-CREDITS.txt
  TF Flowers photographers, individual credits and CC BY 2.0 terms
plain/COMMONS-CREDITS.txt
  Wikimedia Commons records and CC0 source credits via PD12M
plain/LICENSE-Metadata.txt
  CDLA-Permissive 2.0 license for the associated metadata

This private research copy contains no training photographs. It does
not grant a separate redistribution license for the font or editor.
