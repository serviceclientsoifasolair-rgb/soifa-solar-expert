import sys, film as Fm
from PIL import Image
from multiprocessing import Pool
def one(t): return Fm.frame(t).resize((270, 480))
if __name__ == '__main__':
    ts = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [ (a+b)/2 for a,b,n in Fm.SC]
    with Pool(4) as p: ims = p.map(one, ts)
    cols = 6; rows = (len(ims) + cols - 1) // cols; sheet = Image.new('RGB', (cols * 270, rows * 480))
    for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * 270, (k // cols) * 480))
    sheet.save(sys.argv[1]); print(Fm.TOTAL, len(ts))
