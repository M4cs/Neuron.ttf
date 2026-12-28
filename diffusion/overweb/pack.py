"""Lossless web transport and raw TrueType download for the latent editor."""
from pathlib import Path
import hashlib
import json
import sys
from fontTools.ttLib import TTFont
from fontTools.ttLib.woff2 import WOFF2FlavorData

HOME = Path(__file__).resolve().parent

def digest(data):
    return hashlib.sha256(data).hexdigest()

def webfont(src, folder, width):
    src = src.resolve()
    folder = folder.resolve()
    if not folder.is_relative_to(HOME) or folder == HOME:
        raise ValueError("Use a generated directory within overweb")
    assert width in (96,192)
    output = folder / 'site'
    output.mkdir(exist_ok=True, parents=True)
    transport = output / f'Neuron-Overland-{width}.woff2'
    raw = output / f'Neuron-Overland-{width}.ttf'
    manifest = folder / f'transport-{width}.json'
    data = src.read_bytes()
    source = digest(data)
    known = json.loads(manifest.read_bytes()) if manifest.exists() else {}
    if not transport.exists() or source != known.get("source") or digest(transport.read_bytes()) != known.get("woff2"):
        with TTFont(src, lazy=True, recalcTimestamp=False) as f:
            f.flavor = 'woff2'
            f.flavorData = WOFF2FlavorData(transformedTables=set())
            f.save(transport, reorderTables=False)
    hashes = {}
    with TTFont(src, lazy=True, recalcTimestamp=False) as a, TTFont(transport, lazy=True, recalcTimestamp=False) as b:
        required = {'COLR', 'CPAL', 'GSUB', 'GPOS', 'fvar', 'glyf'}
        assert required.issubset(a.reader.keys())
        assert sorted(a.reader.keys()) == sorted(b.reader.keys())
        assert not b.flavorData.transformedTables
        for tag in sorted(a.reader.keys()):
            if tag == 'head':
                # Repacking changes the checksum adjustment. FontTools sets
                # the WOFF2 normalization flag, bit 11, even without transforms.
                x, y = a.reader[tag], b.reader[tag]
                assert x[:8]+x[12:16]+x[17:] == y[:8]+y[12:16]+y[17:]
                assert y[16] == (x[16]|8)
            else:
                assert a.reader[tag] == b.reader[tag], tag
                hashes[tag] = digest(b.reader[tag])
        axes = {x.axisTag:[x.minValue,x.defaultValue,x.maxValue] for x in b['fvar'].axes}
        assert axes.get('PLAY',[None])[0] == 0 and axes['PLAY'][-1] == 8
    assert source == digest(src.read_bytes()), 'The font changed during packing'
    raw.write_bytes(data)
    assert digest(raw.read_bytes()) == source
    result = dict(source=source, bytes=len(data), woff2=digest(transport.read_bytes()),
                  webBytes=transport.stat().st_size, tables=hashes, axes=axes)
    manifest.write_text(json.dumps(result, indent=2)+'\n',encoding='utf8',newline='\n')
    print(f"{len(data):,} raw bytes, {result['webBytes']:,} WOFF2 bytes, {len(hashes)} exact tables plus head except checksum and normalization flag.")

if __name__=='__main__':
    webfont(HOME / sys.argv[1] / 'Latent.ttf', HOME / sys.argv[2], int(sys.argv[3]))
