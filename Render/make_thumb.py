"""Small pictures for the phone app's list, cut from the finished Lock Screen stills: make_thumb.py <car> [...]"""
import sys,os,subprocess,tempfile
from PIL import Image
from cars import CARS,K
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../Phone"); W,H=1320,2868
for car in sys.argv[1:]:
    digital=car not in CARS and car!="volvo"
    cy=H/2+(.73*W*.95/(2.2*K) if digital else .93*W/(3.95 if car=="volvo" else CARS[car]["view"]*K)); h=W*514/422
    for m in("day","night"):
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(["sips","-s","format","png",f"{R}/Wallpapers/{car}_rev_{m}.heic","--out",t+"/a.png"],check=True,stdout=subprocess.DEVNULL)
            Image.open(t+"/a.png").convert("RGB").crop((0,round(cy-h/2),W,round(cy+h/2))).resize((422,514),Image.LANCZOS).save(f"{R}/Thumbs/{car}_{m}.jpg",quality=88)
    print(car,"thumbnails")
