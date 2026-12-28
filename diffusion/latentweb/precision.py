"""Compare native CSS layer scales on particularly narrow 1× displays."""
from audit import arguments
from variants import run

if __name__=='__main__':
    views=[(w,844,1) for w in (320,345,360,375,390,412,430,480)]
    cases={'default':'','4px':'--cell:4px','8px':'--cell:8px','12px':'--cell:12px',
           'nearest':'image-rendering:pixelated'}
    run(arguments(),views,cases,'precision')
