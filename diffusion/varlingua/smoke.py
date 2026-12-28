"""Minimal standalone GSUB classifier. No learned weights, glyph art or scene engine."""
from io import BytesIO
from prepare import *
from string import ascii_lowercase
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont
import uharfbuzz as hb

def font(words):
    verbs=list(snapshot()['acts'])
    def identifier(tag):
        return 'noun'+str(tag['id']) if 'id' in tag else 'verb'+str(verbs.index(tag['action']))
    lookup={identifier(d):d for d in words.values()}
    group=lambda pre:[pre+c for c in ascii_lowercase]
    letters=group('g');front=group('f');end=group('e')
    names=['.notdef','breakchar']+letters+front+end+sorted(lookup)
    mapping={i:'breakchar' for i in range(32,127)}
    mapping.update({ord(c):g for c,g in zip(ascii_lowercase,letters)})
    b=FontBuilder(1024,isTTF=True)
    b.setupGlyphOrder(names)
    b.setupCharacterMap(mapping)
    b.setupGlyf({g:TTGlyphPen(None).glyph() for g in names})
    b.setupHorizontalMetrics({g:(0,0) for g in names})
    b.setupHorizontalHeader(ascent=800,descent=-224)
    b.setupNameTable({'familyName':'Varlingua Routing Proof','styleName':'Regular','psName':'Varlingua-Routing-Proof','fullName':'Varlingua Routing Proof'})
    b.setupOS2(sTypoAscender=800,sTypoDescender=-224,usWinAscent=800,usWinDescent=224)
    b.setupPost()
    b.setupMaxp()
    b.font.recalcTimestamp=False
    b.font['head'].created=b.font['head'].modified=3765916800
    program=['languagesystem DFLT dflt;', 'languagesystem latn dflt;']
    for key,vals in [('plain',letters),('first',front),('last',end),('word',letters+front)]:
        program.append('@'+key+' = ['+' '.join(vals)+'];')
    program.extend(["feature rlig {","lookup Start {", "ignore sub @word @plain';","sub @plain' by @first;","} Start;",
                    "lookup End {","ignore sub @plain' @word;","sub @plain' by @last;","} End;","lookup Labels {"])
    for token,ref in words.items():
        seq=['f'+token[0]]+['g'+c for c in token[1:-1]]+['e'+token[-1]]
        program.append('sub '+' '.join(seq)+' by '+identifier(ref)+';')
    program+=['} Labels;','} rlig;']
    addOpenTypeFeaturesFromString(b.font,'\n'.join(program))
    data=BytesIO();b.save(data);data=data.getvalue()
    t=TTFont(BytesIO(data));j={t.getGlyphID(n):v for n,v in lookup.items()}
    return data,j
def main():
    aliases=json.loads((OUT/'strict.json').read_bytes())
    data,index=font(aliases)
    face=hb.Face(data);f=hb.Font(face)
    def shape(text):
        b=hb.Buffer();b.add_str(text);b.guess_segment_properties();hb.shape(f,b)
        return [index[g.codepoint] for g in b.glyph_infos if g.codepoint in index]
    for t,d in aliases.items():
        assert shape(t)==[d],t
        assert shape('xx '+t+', '+t+'!')==[d,d],t
        assert not shape('xx'+t),t
        assert not shape(t+'xx'),t
    negative=[r[1] for r in rows(OUT/'tests.jsonl')]
    direct=set(json.loads(BLOCKED.read_bytes()))|set(snapshot()['reserved'])
    for t in [*negative,*direct]:assert not shape(t),t
    (OUT/'Proof.ttf').write_bytes(data)
    info=dict(fontSha=digest(data),fontBytes=len(data),gsubBytes=len(face.reference_table('GSUB').data),glyphs=face.glyph_count,
        targetLabels=len(index),singleton=len(aliases),twoWords=len(aliases),prefixed=len(aliases),suffixed=len(aliases),
        knownWordsRejected=len(direct),heldTermsRejected=len(negative),harfbuzz=hb.version_string(),note='Blank routing proof. Lowercase ASCII input only.')
    write(OUT/'proof.json',info)
    print(info)
if __name__=='__main__':main()
