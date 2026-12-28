"""Compile direct experiments after numerical export. The standalone archive has a separate rebuild.py."""
import sys
from emit import Context
if __name__=='__main__':
    for name in sys.argv[1:] or ['edge9','posterior-edge9','review25-edge9']:
        c=Context(name)
        for s in (2,1):c.compile(s)
