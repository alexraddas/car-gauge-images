"""Animated picture from the finished Lock Screen clips, for the readme or a pull request. Needs ffmpeg (brew install ffmpeg).
make_gif.py <out.gif> <columns> <car>_<sweep|rev|limiter>_<day|night> [...]
The movement is slowed to about half speed, with a pause between loops."""
import sys,os,subprocess,tempfile
from PIL import Image
from cars import CARS,K
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../Phone/Wallpapers/"); out,cols,names=sys.argv[1],int(sys.argv[2]),sys.argv[3:]
W,H,TW,TH,GAP=884,1920,220,236,4; rows=-(-len(names)//cols); FIRST,LAST=33,45      # the movement sits in these frames
size=(cols*(TW+GAP)-GAP,rows*(TH+GAP)-GAP); sheets=[Image.new("RGB",size,"#777") for _ in range(FIRST,LAST+1)]
with tempfile.TemporaryDirectory() as t:
    for k,n in enumerate(names):
        car=n.split("_")[0]; cy=H/2+(.73*W*.95/(2.2*K) if car not in CARS and car!="volvo" else .93*W/(3.95 if car=="volvo" else CARS[car]["view"]*K)); h=W*TH/TW
        subprocess.run(["ffmpeg","-v","error","-y","-i",P+n+".mov","-vf",f"select=between(n\\,{FIRST}\\,{LAST})","-fps_mode","passthrough","-start_number","0",f"{t}/{k}_%02d.png"],check=True)
        for i,s in enumerate(sheets):
            im=Image.open(f"{t}/{k}_{i:02d}.png").convert("RGB").crop((0,round(cy-h/2),W,round(cy+h/2))).resize((TW,TH),Image.LANCZOS); s.paste(im,(k%cols*(TW+GAP),k//cols*(TH+GAP)))
    with open(t+"/list.txt","w") as f:
        for i,s in enumerate(sheets):
            s.save(f"{t}/s{i:02d}.png"); f.write(f"file 's{i:02d}.png'\nduration {.6 if i==0 else 1.0 if i==len(sheets)-1 else .07}\n")
        f.write(f"file 's{len(sheets)-1:02d}.png'\n")
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",t+"/list.txt","-vf","split[a][b];[a]palettegen=max_colors=255:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle","-fps_mode","vfr","-loop","0",out],check=True)
print(out,size,"%.1f MB"%(os.path.getsize(out)/1e6))
