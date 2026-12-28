"""Numerical diagnostics only. Separate palette adaptation from pigment count."""
from measure import *
def main():
    photos,_,mask=rider_batch()
    flowers,rows,train,test=source()
    chosen=sample(rows,test)
    images=np.concatenate([photos,flowers[chosen]])
    classic=np.array(read(OUT/'Fine'/'codec.json')['palette'],np.uint8)
    learned=palette(samples(flowers,train,2),16)
    photo=np.array(read(OUT/'Photo2Small'/'codec.json')['palette'],np.uint8)
    book=np.fromfile(OUT/'Photo2Small'/'decoder.u8',np.uint8).reshape(-1,4)
    tiles=patches(images,2)
    stats=dict(palette16=learned.tolist(),conditions={})
    def record(label,rec,k):
        scores=report(images,rec,mask)
        stats['conditions'][label]=dict(distinct_codes=k,**scores)
        print(label,k,' '.join('%s %.2fdB %.4f SSIM'%(group,scores[group]['pooled_psnr'],scores[group]['ssim_y']) for group in ('cyclists','flowers')),flush=True)
    for name,pal in [('Classic16',classic),('Natural16',learned),('Natural255',photo)]:
        tree=cKDTree(pal)
        pix=pal[tree.query(images.reshape(-1,3))[1]].reshape(images.shape)
        record(name+'Pixel',pix,len(pal))
        remap=tree.query(photo)[1]
        reduced=np.unique(remap[book],axis=0)
        idx=encode(tiles,pal[reduced].reshape(len(reduced),-1))
        rec=pal[reduced[idx]].reshape(len(images),64,96,2,2,3).transpose(0,1,3,2,4,5).reshape(images.shape)
        record(name+'Projected',rec,len(reduced))
    save(OUT/'controls.json',stats)
if __name__=='__main__': main()

