"""Build and verify a standalone three-tier font proof under layers/<key>/tiers."""
import argparse
from layer_core import native,examples,scout,gallery
def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('key',help='Base export folder under camera/lumen')
    p.add_argument('--prompts',nargs=3,metavar=('PANDA','AIRPLANE','WATERFALL'),help='Three explicit prompts')
    p.add_argument('--seeds',type=int,nargs=3,metavar=('PANDA','AIRPLANE','WATERFALL'))
    p.add_argument('--cards',type=int,nargs='+',metavar='INDEX',help='Select up to six zero-based release cards')
    p.add_argument('--paired',action='store_true',help='Add Harbor dog 77 and cat 82 to its first six cards')
    p.add_argument('--review',type=int,metavar='N',help='Only render the N candidate seeds per subject')
    p.add_argument('--review-width',type=int,choices=(96,192,384),default=192)
    p.add_argument('--browser',choices=('none','chrome','firefox','both'),default='none')
    p.add_argument('--mode',choices=('quick','sample','full'),default='full')
    p.add_argument('--audit',action='store_true',help='Read previous receipts and compare all hashes to a fresh numerical pass')
    a=p.parse_args()
    if a.audit:
        from layer_audit import audit
        audit(a.key,a.mode);return
    if a.cards and (a.prompts or a.seeds):p.error('Choose --cards or explicit prompt and seed controls')
    if a.paired and (a.key!='harbor' or a.cards!=list(range(6))):p.error('Use harbor --cards 0 1 2 3 4 5 --paired')
    examples_for_page=gallery(a.key,a.cards,a.paired) if a.cards else examples(a.key,a.prompts,a.seeds)
    if a.review is not None:
        scout(a.key,examples_for_page,a.review,a.review_width);return
    from layer_page import build
    out,m,lines,frames=native(a.key,examples_for_page)
    proof=build(out,m,lines)
    if a.browser!='none':
        from layer_browser import browsers
        browsers(out,m,lines,frames,proof,a.browser,a.mode)
        if a.browser=='both':
            from layer_audit import audit
            audit(a.key,a.mode)
if __name__=='__main__':run()

