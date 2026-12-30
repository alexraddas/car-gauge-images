"""The render jobs for the makes in sets/, one per line: dial, light, what, samples. SETS=<make> picks one make."""
import os
from cars import DIALS
H=os.path.dirname(os.path.abspath(__file__))
def jobs():
    for m in("day","night"):
        seen=set()
        for c,d in DIALS.items():
            f=d["needles"]
            for w in(("hour","minute") if d["kind"]=="clock" else ("needle",))+(("sub",) if d["look"]["sub"] else ()):
                if (f,w) not in seen: seen.add((f,w)); yield c,m,w,128
            yield c,m,"dial",1200
            if os.path.exists(f"{H}/wheels_{c}.json"): yield c,m,"digits",1200
if __name__=="__main__":
    for j in jobs(): print(*j)
