from epic import *

def s1():
    g=bg_room_night()
    g+=person(320,540,1.4,arms="up2",**KING)
    g+=staff(800,780,340)+person(700,560,1.3,arms="raise",flip=True,**PRATIHARI)
    return g
def s2():
    g=bg_anger_room()
    g+=lying(360,700,1.45,mood="sad",**Q2)
    g+=jewels(150,800,1.3)
    g+=bowing(740,560,1.35,angle=-22,flip=True,mood="sad",**KING)
    return g
def s3():
    g=bg_anger_room()
    g+=person(270,560,1.4,arms="raise",mood="stern",**Q2)
    g+=thought(720,265,150,660,440)+person(720,300,0.75,arms="hold",**RAMA)
    g+=person(640,580,1.35,arms="raise",flip=True,**KING)
    return g
def s4():
    g=bg_anger_room()
    g+=sun(190,170,55)+full_moon(500,130,42)
    g+=spark(340,90,12,"#fdf2c4")+spark(620,210,10,"#fdf2c4")+spark(400,240,9,"#fdf2c4")
    g+=person(330,560,1.4,arms="up2",mood="stern",**Q2)
    g+=person(720,580,1.35,arms="hold",flip=True,**KING)
    return g
def s5():
    g=bg_anger_room()
    g+=thought(255,225,160,330,480)
    g+=throne(255,370,0.45)+person(255,290,0.62,arms="hold",**BHARATA)
    g+=thought(745,225,160,400,480)
    g+=tree(650,175,42,"#5b9a45")+tree(840,175,46)+person(745,290,0.62,arms="hold",**RAMA)
    g+=person(330,600,1.25,arms="raise",mood="stern",**Q2)
    g+=person(740,610,1.25,mood="sad",flip=True,**KING)
    return g
def s6():
    g=bg_anger_room()
    g+=lying(400,710,1.35,mood="sad",arms="up2",**KING)
    g+=person(800,560,1.35,arms="hold",mood="stern",flip=True,**Q2)
    return g
def s7():
    g=bg_room()
    g+=person(150,560,1.25,mood="sad",**KING)
    g+=person(390,560,1.25,arms="raise",mood="stern",**Q2)
    g+=bowing(640,580,1.2,angle=-18,flip=True,**SUMANTRA)
    g+=staff(930,780,330)+person(870,570,1.15,flip=True,**SAGE)
    return g

SCENES=[s1,s2,s3,s4,s5,s6,s7]
