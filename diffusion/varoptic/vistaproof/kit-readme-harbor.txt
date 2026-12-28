NEURON.TTF  /  HARBOR
An offline photo study by Max Bridgland
Private research copy

GET STARTED
Extract the complete folder. Open demo.html in a current desktop
Chrome or Firefox browser. Keep plain and compare in the same folder
as demo.html. No installation, local server or network is required.

Choose an example, select Replay and watch the image emerge over 16
steps. Use Show text to inspect the input. Copy full text preserves
the noise needed to reproduce the same result.

COMPARE TWO PET PORTRAITS
Select the dog example at seed 13. Open "Paste a full line or compare
seeds". The second panel should show seed 77. Try the cat at seed 18
and compare it with 82. To view an alternate at full size, enter its
seed in the main editor and select Generate. You can also paste an
exact line into Complete input and select Use this line.

                         Starting line              Alternate line
  a dog, 13 and 77       plain/inputs/p7.txt         compare/dog-77.txt
  a cat, 18 and 82       plain/inputs/p6.txt         compare/cat-82.txt

The first noise character picks a starting composition. Cats and
dogs have two learned looks for each composition. The center helps
select both sides of the portrait. In these two examples adding 64
keeps the starting choice and switches the look. It also changes
the remaining noise, so the comparison includes changes in texture.

TRY THE FONT WITH JAVASCRIPT DISABLED
Open plain/index.html directly. Select one of the 19 subjects and
a step from 0 to 16. Show text reveals the original line. The page
uses the adjacent plain/Harbor.ttf and changes its PLAY axis using
CSS. A browser that blocks local fonts may require the embedded
editor instead.

WHAT THE FONT DOES
The input contains a prompt, a vertical bar, 12,296 noise characters
and a final period. The editor prepares that line and controls replay.
The font uses learned probabilities to sample a small latent grid and
draws a 192 by 128 color image. Its vocabulary covers 19 subject
families. Other words can have little or no effect. The larger
diffusion model supplied examples during offline training. Only the
smaller sampler runs inside this font.

FILES
demo.html              Editor with embedded font and credits
plain/index.html       Script-free proof with 19 exact examples
plain/Harbor.ttf       Font required by the script-free page
plain/inputs.txt       The 19 proof inputs, one line per example
plain/inputs/          Individual text files for those 19 examples
compare/               Two additional pet inputs
SHA256SUMS.txt         SHA-256 for the other 29 files, by relative name

Check a file against its entry in SHA256SUMS.txt. In PowerShell run

  Get-FileHash -Algorithm SHA256 .\plain\Harbor.ttf

On systems with sha256sum, check every file from this folder with

  sha256sum -c SHA256SUMS.txt

CREDITS AND LICENSE INFORMATION
The following notices cover both training rounds. Keep them with the
package. Links in the notices and editor's credits are citations.
Offline playback does not need them to be opened.

plain/TF-FLOWERS-CREDITS.txt
  TF Flowers photographers, individual credits and CC BY 2.0 terms
plain/COMMONS-CREDITS.txt
  6,463 Wikimedia Commons source records marked CC0 by PD12M
plain/LICENSE-Metadata.txt
  CDLA-Permissive 2.0 license for the associated metadata

This private research copy contains no training photographs. It does
not grant a separate redistribution license for the font or editor.
