FPS=30
SEG=[(1.40,14.60),(15.34,28.42),(28.74,40.60)]        # kept source ranges (s)
def s2o(t):
    o=0
    for a,b in SEG:
        if t<a: return o
        if t<=b: return o+t-a
        o+=b-a
    return o
DUR=sum(b-a for a,b in SEG); N=int(DUR*FPS)
def o2s(o):
    for a,b in SEG:
        if o<b-a: return a+o
        o-=b-a
    return SEG[-1][1]-1/FPS
# (line-1 time, line-2 time, [lines], hero)  source seconds
C=[(1.40,1.68,["PYARE","SAATHIYON"],0),(2.02,0,["NAMASKAR"],0),(2.45,3.28,["MP EXAMS","RWA"],1),(3.92,4.72,["AAP","SABHI NE"],0),
(5.20,5.84,["ITNA SAARA","PYAAR DIYA"],1),(6.54,7.14,["UMEED","NAHI THI"],0),(7.62,8.24,["LEKIN AAP","LOGON NE"],0),(8.66,8.96,["JAB ITNA","PYAAR DIYA"],0),
(9.94,10.56,["TOH BAHUT","JALDI"],1),(10.92,11.50,["AAP LOGON","KE LIYE"],0),(12.44,12.60,["EK","BEHTAREEN"],1),(13.46,13.70,["CHEEZ HONE","WALI HAI"],1),
(15.34,16.16,["MP EXAMS","KE SABHI"],0),(17.04,17.64,["SHROTAON","KO AUR"],0),(18.24,18.76,["DARSHAKON","KO"],0),(19.12,19.40,["NAV","VARSH KI"],1),
(19.96,20.26,["BAHUT","BAHUT"],0),(20.46,20.72,["SHUBH","KAMNAYEIN"],1),(21.18,21.48,["UMEED","KARTA HOON"],0),(21.98,22.14,["YE","NAV VARSH"],0),
(22.54,23.28,["AAP LOGON KE","JEEVAN MEIN"],0),(23.74,0,["ROJGAR"],1),(24.70,0,["KHUSHI"],1),(25.08,0,["ANAND"],1),(25.62,0,["UTSAH"],1),
(26.02,26.62,["AUR","PARIVARIK"],0),(27.18,27.66,["KHUSHIYAN","LEKAR AAYE"],0),(28.80,29.22,["AUR IS","VARSH"],0),(29.46,29.92,["KAISE BHI","KARKE"],0),
(30.24,30.48,["AAPKO","EK PAD"],1),(30.84,31.24,["ZAROOR","LENA HAI"],1),(32.13,32.34,["BAAKI","MILTE HAIN"],0),(33.20,34.38,["HAMARI TEAM","KE SAATH"],0),
(34.94,35.56,["EK NAYE","ZABARDAST"],1),(36.14,36.62,["SHUBHARAMBH","KE SAATH"],1),(37.02,37.36,["TAB TAK","KE LIYE"],0),(37.60,0,["NAMASKAR"],1),
(38.42,0,["SHUKRIYA"],1),(38.92,0,["DHANYAVAAD"],1)]
# zoom beats: source time, start zoom, end zoom (slow push), hard cut?
Z=[(1.40,1.00,1.05),(5.20,1.16,1.20),(6.54,1.00,1.05),(9.94,1.12,1.16),(12.42,1.20,1.22),(13.34,1.06,1.09),(15.34,1.00,1.05),(19.12,1.14,1.20),
(21.18,1.00,1.05),(23.74,1.08,1.09),(24.70,1.12,1.13),(25.08,1.16,1.17),(25.62,1.20,1.21),(26.02,1.00,1.06),(28.74,1.12,1.14),(30.24,1.20,1.25),
(32.13,1.00,1.05),(34.94,1.14,1.18),(37.02,1.00,1.03),(37.60,1.06,1.07),(38.42,1.11,1.12),(38.92,1.16,1.22)]
PAN=(13.34,14.60,915)     # cutaway move to the COMING SOON banner already on the screen behind
