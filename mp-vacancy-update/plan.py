FPS=30
# (from, to) source seconds removed: fumbles first, then long pauses tightened to ~0.16 s
FUM=[(26.17,26.90),(31.90,35.72),(41.70,41.965)]
PAU=[(12.17,12.57),(14.90,15.33),(17.33,17.62),(19.00,19.34),(9.15,9.47),(30.89,31.23),(42.28,42.66),(45.04,45.35),(48.10,48.58),(52.96,53.29),(56.30,56.66),(61.51,61.88),(62.94,63.25),(65.91,66.37),(68.63,69.01),(71.65,72.08),(39.09,39.37)]
REM=sorted(FUM+[(a+.09,b-.07) for a,b in PAU]); START,END=1.02,73.55
SEG=[];t=START
for a,b in REM: SEG.append((t,a)); t=b
SEG.append((t,END))
# snap every cut to the 30 fps grid so picture and sound stay together
SEG=[(round(a*FPS)/FPS,round(b*FPS)/FPS) for a,b in SEG]
f=[(i,s) for i,s in enumerate(SEG)]
def s2o(t):
    o=0
    for a,b in SEG:
        if t<a: return o
        if t<b: return o+t-a
        o+=b-a
    return o
DUR=sum(b-a for a,b in SEG); N=round(DUR*FPS)
def o2s(o):
    for a,b in SEG:
        if o<b-a-1e-6: return a+o
        o-=b-a
    return SEG[-1][1]-1/FPS
C=[(1.02,1.28,"pyaare","saathiyon"),(1.66,1.92,"madhya","pradesh"),(2.18,3.42,"ke andar kai saari","vacancies"),(4.18,5.56,"aapki esb ke","calendar mein"),
(6.34,6.78,"dikhai","gayi hai"),(7.08,7.78,"lekin bahut saari","aisi vacancies"),(8.70,0,"","bhi hai"),(9.45,10.10,"jiske baare mein","kisi bhi prakar"),
(10.82,11.14,"ka koi","jikr nahi hai"),(11.74,12.56,"lekin aap","akhbaar ki"),(13.26,13.82,"cutting mein","unhe zaroor"),(14.30,0,"","dekhte hain"),
(15.32,16.04,"chaahe janjatiya","karya vibhag"),(16.76,17.62,"ke antargat","shikshak"),(18.04,18.32,"bharti","pariksha ho"),(19.33,20.45,"ya phir madhya","pradesh mein"),
(20.94,21.36,"gram","panchayat"),(21.70,22.20,"sachiv","bharti pariksha"),(23.22,24.22,"ya chhatravas","adhikshak ki"),(25.27,25.55,"bharti","pariksha ho"),
(26.90,0,"","sambhavna hai"),(27.58,28.32,"homeguard ki","bharti"),(28.66,-1,"",""),(30.42,30.68,"aapki","ho sakti hai"),
(35.75,36.24,"iske alawa","chhatravas"),(36.92,37.56,"adhikshak ki","bharti"),(37.80,-1,"",""),
(39.36,40.24,"aur saath hi saath","gram panchayat"),(40.82,41.34,"sachiv ki","bharti"),(41.97,-1,"",""),(44.02,44.32,"aapki","ho sakti hai"),
(45.34,46.10,"toh aap apne","subject par"),(46.80,47.22,"abhi se","command kijiyega"),(48.57,49.01,"aur apne","subject par"),(49.55,49.98,"command","karte hue"),
(50.69,51.21,"saare","pyq ko bhi"),(52.23,52.45,"laga","dijiyega"),(53.28,53.71,"sambhavit","prashnon"),(54.17,54.37,"ko bhi","lagaiyega"),
(54.87,55.51,"taaki aapki","taiyari mein"),(56.65,57.30,"poori","taakat ke saath"),(58.01,58.21,"aap","lag sakein"),(59.03,59.59,"baaki main aapko","bata doon"),
(59.93,60.17,"ki ye","vacancies"),(60.55,61.07,"jab bhi","aayegi"),(61.87,62.47,"achanak se","aayegi"),(63.24,63.89,"aur jaldi hi","exam ho jayega"),
(64.67,65.43,"aapko samay bhi","nahi milega"),(66.36,66.80,"isliye","abhi se"),(67.20,67.49,"taiyari","karna"),(67.83,68.07,"baaki","milte hain"),
(69.00,69.55,"kisi naye","video ke saath"),(70.13,70.35,"tab tak","ke liye"),(70.71,0,"","namaskar"),(71.23,0,"","dhanyavaad"),(72.07,0,"","shukriya")]
# camera: (source time, zoom at start, zoom at end)
Z=[(1.02,1.00,1.05),(3.42,1.14,1.18),(4.18,1.00,1.06),(7.08,1.10,1.13),(9.45,1.00,1.04),(11.14,1.16,1.19),(11.74,1.02,1.06),(13.26,1.12,1.16),(15.32,1.14,1.17),(17.62,1.20,1.22),(19.33,1.14,1.17),(20.94,1.20,1.22),
(23.22,1.14,1.17),(25.27,1.19,1.21),(26.90,1.20,1.22),(27.58,1.02,1.05),(28.66,1.16,1.20),(29.48,1.04,1.07),(35.75,1.12,1.16),(37.80,1.20,1.23),(38.44,1.04,1.06),(39.36,1.00,1.05),(41.97,1.16,1.20),(43.75,1.15,1.17),
(45.34,1.15,1.19),(48.57,1.00,1.05),(50.69,1.14,1.18),(53.28,1.02,1.06),(56.65,1.16,1.20),(58.01,1.02,1.03),(59.03,1.00,1.05),(61.87,1.16,1.20),(63.24,1.04,1.08),(64.67,1.12,1.18),(66.36,1.20,1.23),(67.83,1.00,1.03),(69.00,1.04,1.07),(70.71,1.10,1.16)]
HERO={"vacancies","jikr nahi hai","sambhavna hai","5000","3000","pyq ko bhi","taakat ke saath","abhi se","nahi milega","shukriya","saathiyon"}

# full-screen stock cutaways: (from, to, mixkit clip id, clip start, horizontal crop centre)
BR=[(12.48,15.00,41192,0.15,.60),(46.80,48.30,50109,0.0,.46),(56.63,57.95,21587,0.6,.56),(61.85,63.10,28902,0.5,.5),(64.67,66.10,28889,1.0,.525)]
# split-screen beats (speaker on top, animated panel below)
SPL=[(15.26,26.18),(43.75,46.80)]
