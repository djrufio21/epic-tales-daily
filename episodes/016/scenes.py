from epic import *

def s1():
    g=bg_rooftop()
    g+=person(330,540,1.35,arms="raise",mood="stern",**MANTHARA)
    g+=person(640,550,1.3,arms="up2",flip=True,**NURSE)
    return g
def s2():
    g=bg_room()
    g+=person(300,540,1.4,**Q2)
    g+=person(680,550,1.35,arms="up2",mood="stern",flip=True,**MANTHARA)
    return g
def s3():
    g=bg_room()
    g+=person(320,540,1.4,arms="raise",**Q2)+necklace(400,410,1.0)
    g+=person(680,550,1.35,mood="stern",flip=True,**MANTHARA)
    return g
def s4():
    g=bg_room()
    g+=person(300,540,1.4,arms="hold",**Q2)
    g+=person(680,550,1.35,arms="raise",mood="stern",flip=True,**MANTHARA)
    g+=necklace(560,760,1.0)
    return g
def s5():
    g=bg_room_night()
    g+=person(380,540,1.4,mood="sad",**Q2)
    g+=whisper(495,430,1.3)
    g+=person(640,550,1.3,arms="hold",mood="stern",flip=True,**MANTHARA)
    return g
def s6():
    g=bg_room_night()
    g+=person(170,560,1.3,mood="stern",**Q2)
    g+=person(330,580,1.15,arms="raise",mood="stern",**MANTHARA)
    g+=thought(690,290,250,340,480)
    g+=person(640,245,0.85,eyes=False,**KING)+person(735,250,0.85,arms="hold",flip=True,**Q2)
    g+=chariot(680,440,0.85)
    g+=spark(510,170,18,"#f1c40f")+spark(870,170,18,"#f1c40f")
    return g
def s7():
    g=bg_anger_room()
    g+=lying(450,700,1.55,mood="sad",**Q2)
    g+=jewels(790,790,1.5)
    return g

SCENES=[s1,s2,s3,s4,s5,s6,s7]
