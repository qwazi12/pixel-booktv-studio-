import cv2,numpy as np
p1=cv2.imread('v1.png');p2=cv2.imread('v2.png');p3=cv2.imread('v3.png')
def gc(im,polys,s,grow=16,core=22):
    pr=np.zeros(im.shape[:2],np.uint8)
    for q in polys: cv2.fillPoly(pr,[(np.array(q)*s).astype(np.int32)],1)
    K=lambda r:cv2.getStructuringElement(2,(2*r+1,2*r+1))
    m=np.full(pr.shape,cv2.GC_BGD,np.uint8)
    m[cv2.dilate(pr,K(grow))>0]=cv2.GC_PR_BGD; m[pr>0]=cv2.GC_PR_FGD; m[cv2.erode(pr,K(core))>0]=cv2.GC_FGD
    cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
    o=((m==1)|(m==3)).astype(np.uint8)
    o=cv2.morphologyEx(cv2.morphologyEx(o,cv2.MORPH_OPEN,K(2)),cv2.MORPH_CLOSE,K(5))
    n,l,st,_=cv2.connectedComponentsWithStats(o)
    for i in range(1,n):
        if st[i][4]<1500:o[l==i]=0
    return o*255
grp=[(325,560),(330,510),(345,540),(372,480),(415,470),(400,520),(420,560),(445,575),(500,570),(540,515),(562,520),(552,552),(515,590),(545,625),(600,552),(608,590),(590,640),(655,670),(712,735),(806,795),(770,832),(690,768),(672,810),(665,850),(708,890),(690,915),(640,860),(625,905),(560,820),(540,840),(552,915),(640,975),(640,1040),(585,1035),(515,1080),(552,1090),(515,1138),(478,1100),(440,1110),(480,1150),(440,1210),(390,1250),(320,1250),(305,1300),(350,1335),(300,1425),(285,1400),(230,1470),(180,1500),(205,1530),(130,1620),(60,1560),(0,1560),(0,1430),(75,1370),(70,1310),(120,1290),(150,1205),(215,1180),(225,1110),(270,1095),(300,1060),(300,1000),(230,900),(215,865),(150,840),(165,780),(200,755),(260,790),(300,740),(390,680),(425,650),(360,640)]
rt=[(680,470),(720,455),(740,480),(817,450),(817,735),(770,700),(745,690),(720,640),(725,560),(700,510)]
m1=gc(p1,[grp,rt],2202/2000)
head=[(60,620),(58,760),(130,830),(190,980),(180,1050),(225,1065),(235,1095),(300,1092),(325,1120),(325,1145),(385,1205),(420,1215),(440,1205),(510,1130),(610,1130),(760,1115),(840,1160),(899,1260),(899,560),(860,430),(700,330),(500,300),(300,360),(150,480),(80,570)]
m2=gc(p2,[head],1,10,14)
cv2.imwrite('m1.png',m1);cv2.imwrite('m2.png',m2)
# lettering on p3
k=(p3.max(2)<40).astype(np.uint8)
def let(polys):
    r=np.zeros(k.shape,np.uint8)
    for q in polys: cv2.fillPoly(r,[(np.array(q)*2086/2000).astype(np.int32)],1)
    E=lambda d:cv2.getStructuringElement(2,(d,d))
    q=cv2.morphologyEx(cv2.morphologyEx(k*r,cv2.MORPH_CLOSE,E(3)),cv2.MORPH_OPEN,E(11))
    for _ in range(9): q=cv2.dilate(q,E(3))&k&r|q
    n,l,st,_=cv2.connectedComponentsWithStats(q)
    o=np.zeros_like(q)
    for i in range(1,n):
        if st[i][4]>700:o[l==i]=1
    return cv2.dilate(o,cv2.getStructuringElement(2,(15,15)))*255
a=let([[(445,535),(500,530),(520,700),(620,690),(625,515),(670,515),(675,650),(745,640),(780,490),(820,490),(770,800),(725,805),(735,690),(680,710),(670,830),(480,860)],[(645,800),(705,800),(700,945),(800,850),(820,865),(700,1000),(645,1000)]])
b=let([[(70,1690),(270,1415),(300,1430),(250,1640),(275,1690),(250,1720),(190,1710),(130,1800),(70,1720)],[(190,1700),(240,1600),(375,1435),(410,1450),(350,1620),(375,1670),(300,1690),(250,1780),(225,1770),(215,1650)],[(345,1650),(495,1350),(530,1360),(475,1640),(515,1640),(515,1720),(395,1978),(372,1972),(440,1760),(250,1895),(205,1880),(205,1840),(445,1660),(440,1560)]])
for q in ([(672,985),(692,940),(800,855),(815,868),(715,985)],[(728,810),(738,690),(775,690),(752,812)]):
    cv2.fillPoly(a,[(np.array(q)*2086/2000).astype(np.int32)],255)
cv2.imwrite('sa.png',a);cv2.imwrite('sb.png',b)
al=cv2.dilate(cv2.bitwise_or(a,b),np.ones((7,7),np.uint8))
pl=cv2.inpaint(p3,al,7,cv2.INPAINT_TELEA);cv2.imwrite('plate3.png',pl)
def ov(im,m): 
    a=(m/255.)[...,None]*.75+.25; return (im*a+np.array((0,255,0))*(1-a)).astype(np.uint8)
def sz(x,h=1000):return cv2.resize(x,(int(x.shape[1]*h/x.shape[0]),h))
cv2.imwrite('mk.png',np.hstack([sz(ov(p1,m1)[450:1850]),sz(ov(p2,m2)[280:1380]),sz(ov(p3,cv2.bitwise_or(a,b))[500:]),sz(pl[500:])]))
