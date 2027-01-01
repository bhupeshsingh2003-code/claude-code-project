# Tight lowercase grotesk in the reference's manner, with its hooked "t"
from fontTools.ttLib import TTFont; from fontTools.pens.svgPathPen import SVGPathPen; from fontTools.pens.boundsPen import BoundsPen
F=TTFont('H.otf'); GS=F.getGlyphSet(); CM=F.getBestCmap(); U=F['head'].unitsPerEm; XH=532; K=XH/200
T="M0,248 L50,248 L50,200 L156,200 L156,162 L50,162 L50,76 C50,24 107,24 107,72 L107,129 L156,129 L156,80 C156,-32 0,-32 0,84 Z"
GAP=.012*XH; SP=.36*XH
# side weights: straight stems keep a hair gap, rounds kiss the neighbour like in the reference
SW=.004*XH   # outline added to reach the reference's weight
R='aceogqdbpshmnrutvwxyzfkj0123456789'
LR='acdegoqsvwxyz0235689j'; RR='abceghopqsvwxyzkrtf02356789'
def line(txt):
    x=0;o=[]
    for i,c in enumerate(txt):
        if c==' ': x+=SP; continue
        if i and txt[i-1]!=' ': p=txt[i-1]; x+= (-.03 if (p in 'bceopsgq0' and c in 'acdegoqs0') else .005 if (p in RR and c in LR) or (p in 'rkvwyxzf') else .03 if (p in 'bceops' or c in 'acdegoqs') else .045)*XH
        if c=='t': o.append(f'<path transform="translate({x},0) scale({K})" d="{T}" stroke="none"/>'); x+=156*K; continue
        n=CM[ord(c)]; b=BoundsPen(GS); GS[n].draw(b); p=SVGPathPen(GS); GS[n].draw(p); x0,y0,x1,y1=b.bounds
        if c=='a': x1-=.03*XH
        o.append(f'<path transform="translate({x-x0+SW/2},0)" d="{p.getCommands()}"/>'); x+=x1-x0+SW
    return ''.join(o),x
ASC,DSC=1.52*XH,.47*XH
def svgline(txt,xh,x,y):
    g,w=line(txt); s=xh/XH; W=int(w*s+8); H=int((ASC+DSC)*s+4)
    return f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{W}" height="{H}"><g fill="#fff" stroke="#fff" stroke-width="{SW}" stroke-linejoin="miter" transform="translate(3,{ASC*s+2}) scale({s},{-s})">{g}</g></svg>',W,H
