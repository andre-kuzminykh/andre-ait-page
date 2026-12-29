# кадры из видео: PYTHONPATH=<папка с Pillow> python3 tools/qa/frames.py видео.webm from_s to_s step_s COLS WIDTH out.jpg
import sys,subprocess,os,glob
from PIL import Image
v,a,b,st,cols,w,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]),sys.argv[7]
d=out+'.f'; os.makedirs(d,exist_ok=True)
for f in glob.glob(d+'/*.png'): os.unlink(f)
subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',v,'-vf','fps=%s'%(1/st),d+'/%03d.png'],check=True)
fs=sorted(glob.glob(d+'/*.png')); ims=[Image.open(f) for f in fs]; h=int(ims[0].height*w/ims[0].width)
rows=(len(ims)+cols-1)//cols; g=Image.new('RGB',(cols*(w+6)+6,rows*(h+6)+6),(70,70,80))
for i,m in enumerate(ims): g.paste(m.convert('RGB').resize((w,h),Image.LANCZOS),(6+(i%cols)*(w+6),6+(i//cols)*(h+6)))
g.save(out,quality=88); print(out,g.size,len(ims))
