"""Datsun and Nissan dials. Measured with measure.py: 1 = middle of the scale marks, angles clockwise from 12 o'clock.
The Kanto Seiki rev counters (240Z, 510, Hakosuka, R33) really are uneven, so every printed number has its own measured angle."""
TEAL=dict(filter=(.42,1,.74),cfilter=(.80,.85,.62),emit=.20,bulbs=[(-.5,-.75,.85,.95),(.5,-.75,.85,.95),(0,.7,.7,.50)],base=.32,lamp=((.42,1,.76),105))   # bulbs in the rim wash green-blue light over the face
WHITE=dict(filter=(1,.95,.82),cfilter=(1,.85,.70),emit=.92,bulbs=[(-.6,-.72,.85,.92),(.6,-.72,.85,.92),(0,.80,.60,.60)],base=.36,lamp=((1,.90,.74),20))
AMBER=dict(filter=(1,.30,.045),cfilter=(1,.55,.45),emit=.98,bulbs=[(-.6,-.72,.85,.92),(.6,-.72,.85,.92),(0,.80,.60,.60)],base=.36,lamp=((1,.45,.16),16))
IVORY,RED=(.84,.83,.76),(.88,.070,.045)
BLACK=(.0050,.0050,.0052)
def look(needle,hub,night,screws=(),view=2.28,base=.0085,**k):
    d=dict(view=view,dial=dict(base=base,rough=.55,spec=.24,grain=(75,.34)),needle=needle,hub=hub,screws=list(screws),screw="cross",per=10,window=None,sub=None,**night); d.update(k); return d
chrome=lambda r:dict(r=r,h=.31,color=BLACK,rough=.30,over=True,pip=False,rim=(.62,.62,.62))
Z=lambda x:look(dict(tip=.965,tail=0,w0=.060,w1=.055,point=0,round=True,color=IVORY,glow=.05),chrome(.134),TEAL,[(-x,0),(x,0)],base=.0110)
B=lambda:look(dict(tip=1.0,tail=0,w0=.036,w1=.028,point=0,color=IVORY,glow=.05),dict(r=.092,h=.31,color=(.62,.58,.47),rough=.45,over=True,pip=False),TEAL)
red=lambda hub,holder,tip=.98,w=.046:dict(tip=tip,tail=.235,w0=w,w1=w*.72,point=0,color=RED,glow=.62,tailbar=(.262,holder))
def oil(dy,out): return dict(window=dict(top=(.475,.575+dy),low=(.640,.740+dy),arc=None,out=out,depth=.18),sub=dict(pivot=(0,.40+dy),aim=None,sweep=39,length=.500,w=.030,color=RED))   # moves with the watch's choice; the scale's 0 and 8 are 39 degrees either side
NISMO=[(0,236.3),(1,246.2),(2,261.3),(3,276.0),(11,485.3)]
UH=.75
DIALS={
 "nis_240z_tach":dict(label="Datsun 240Z rev counter",needles="nis240z",kind="tach",shown=[0,1,2,3,4,5,6],look=Z(.385),
    scale=[(0,235.8),(.5,247.0),(1,261.3),(1.5,275.8),(2,290.1),(2.5,304.1),(3,318.0),(3.5,331.9),(4,345.4),(4.5,359.6),(5,374.0),(5.5,389.9),(6,405.8),(6.5,424.4),(7,442.6),(7.5,462.2),(8,484.1)]),
 "nis_240z_speedo":dict(label="Datsun 240Z 160 mph",needles="nis240z",kind="speedo",shown=[0,20,40,60,80,100,120],look=Z(.335),
    scale=[(0,224.3),(10,234.0),(20,251.2),(30,269.6),(40,288.4),(50,306.9),(60,325.1),(70,343.3),(80,361.3),(90,379.4),(100,397.3),(110,415.2),(120,432.8),(130,450.2),(140,467.4),(150,484.2),(160,501.3)]),
 "nis_510_tach":dict(label="Datsun 510 SSS rev counter",needles="nis510",kind="tach",shown=[0,1,2,3,4,5,6],look=B(),
    scale=[(0,231.7),(1,257.7),(2,286.5),(3,314.6),(4,342.4),(5,371.2),(6,403.7),(7,440.8),(8,482.1)]),
 "nis_510_speedo":dict(label="Datsun 510 SSS 180 km/h",needles="nis510",kind="speedo",shown=[0,20,40,60,80,100,120],look=B(),
    scale=[(0,245.7),(10,250.9),(20,260.4),(30,273.5),(40,287.4),(180,487.1)]),
 "nis_hako_tach":dict(label="Skyline GT-R Hakosuka 10000 rpm",needles="nishako",kind="tach",U=UH,shown=[0,10,20,30,40,50,60],
    scale=[(0,239.2),(10,259.9),(20,283.2),(30,305.7),(40,327.0),(50,349.0),(60,371.6),(70,393.2),(80,417.9),(90,447.4),(100,480.9)],
    look=look(dict(tip=1.09*UH,tail=.36*UH,w0=.052*UH,w1=.040*UH,point=0,color=IVORY,glow=.05),chrome(.185*UH),TEAL,[(-.60*UH,0),(.60*UH,0)],view=2.22,base=.0100)),
 "nis_r33_tach":dict(label="Skyline GT-R R33",needles="nisr33",kind="tach",shown=[0,1,2,3,4,5,6],
    scale=[(0,180.2),(1,201.4),(2,226.4),(3,251.2),(4,275.6),(5,300.5),(6,326.0),(7,353.2),(8,380.3),(9,407.5),(10,434.5)],
    look=look(red(0,.075,.99,.054),dict(r=.148,h=.16,color=(.010,.010,.011),rough=.40,over=False),WHITE,base=.0125)),
 "nis_r34_tach":dict(label="Skyline GT-R R34",needles="nisr34",kind="tach",shown=[0,1,2,3,4,5,6],scale=[(0,236.5),(1,255.25),(10,484.8)],
    look=look(red(0,.090),dict(r=.150,h=.16,color=(.012,.012,.013),rough=.36,over=False),WHITE,[(-.325,0),(.325,0)],base=.0125,**oil(.03,1.05))),
 "nis_r34_nismo_black":dict(label="Skyline GT-R R34 Nismo, black",needles="nisr34nb",kind="tach",shown=[0,1,2,3,4,5,6],scale=NISMO,
    look=look(red(0,.080),dict(r=.143,h=.16,color=(.085,.085,.085),rough=.50,over=False),AMBER,[(-.324,0),(.324,0)],base=.0130,**oil(0,.985))),
 "nis_r34_nismo_white":dict(label="Skyline GT-R R34 Nismo, white",needles="nisr34nw",kind="tach",shown=[0,1,2,3,4,5,6],scale=NISMO,
    look=look(red(0,.080),dict(r=.143,h=.16,color=(.012,.012,.012),rough=.45,over=False),{**AMBER,"filter":(90,22,4),"cfilter":(1,.50,.35),"lamp":((1,.45,.16),3)},[(-.324,0),(.324,0)],base=.62,**oil(0,.985))),   # black print, so the filter has to lift it to light it up
 "nis_r35_tach":dict(label="GT-R R35",needles="nisr35",kind="tach",shown=[0,1,2,3,4,5,6],scale=[(0,229.8),(8,430.6)],
    look=look(dict(tip=1.02,tail=.31,w0=.050,w1=.034,point=0,color=(.95,.34,.045),glow=.75),dict(r=.135,h=.16,color=(.008,.008,.008),rough=.35,over=False),WHITE,view=2.52,base=.0100,ring=(1.190,.055),lit=.35)),
}
