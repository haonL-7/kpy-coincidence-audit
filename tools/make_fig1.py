"""Figure 1 (v7) - one site set, four reference sets.
Changes after the Claude review:
  - the Excess bar panel is gone; the excess is a numeric column in panel b (sites | P | d pp)
  - panel a restored to three pooled strata (11 ticks each), as in the original
  - coverage panel: expected shown as a hollow circle on the 'all Kpy sites' row only,
    P = 0.275 in the same P column as panel b, axis aligned with panel b
  - legend explains the pale connecting line
"""
import os, sys, re, math
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.lines import Line2D

BASE = os.environ.get("KPY_BASE", r"C:\Users\Administrator\Desktop\丙酮酰化")
sys.path.insert(0, os.path.join(BASE, "tools"))
from kpydata import load_sites

OUT = os.path.join(BASE, "figs")
SUB = os.path.join(OUT, "submission")
plt.rcParams.update({"font.family":"Arial","font.size":7,"axes.labelsize":7.2,"axes.titlesize":7.8,
 "xtick.labelsize":6.6,"ytick.labelsize":6.6,"axes.linewidth":0.6,"xtick.major.width":0.6,"ytick.major.width":0.6,
 "xtick.major.size":2.4,"ytick.major.size":2.4,"axes.spines.top":False,"axes.spines.right":False,
 "savefig.bbox":"standard","savefig.pad_inches":0,"pdf.fonttype":42,
 "mathtext.fontset":"custom","mathtext.rm":"Arial","mathtext.it":"Arial:italic"})
BLUE="#0072B2"; RED="#D55E00"; GREY="#555555"; LT="#9EC9E2"

def wilson(k,n,z=1.96):
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return (p,max(0,c-h),min(1,c+h))

kpy=pd.read_csv(os.path.join(BASE,"data","kpy_sites.csv"))
kpy["acc"]=kpy["Uniprot ID"].astype(str).str.strip(); kpy["pos"]=kpy["Positions within proteins"].astype(int)
ks=[(a,int(p)) for a,p in zip(kpy.acc,kpy.pos)]
site_mods=load_sites()
proteins=pd.read_csv(os.path.join(BASE,"data","protein_lysines.csv"), dtype=str).fillna("")
gene_of=dict(zip(proteins.acc, proteins.gene))
HIST=re.compile(r"^(H1|H2A|H2B|H2AX|H3|H4|HIST|CENP)",re.I)
hist_acc={a for a,g in gene_of.items() if HIST.match(g)}
kpy_h=[s for s in ks if s[0] in hist_acc]; kpy_nh=[s for s in ks if s[0] not in hist_acc]
def multi(g):
    a=[s for s in g if s in site_mods]; return sum(1 for s in a if len(site_mods[s])>=2), len(a)
mA=multi(ks); mH=multi(kpy_h); mN=multi(kpy_nh)
cH=(len([s for s in kpy_h if s in site_mods]),len(kpy_h))
cN=(len([s for s in kpy_nh if s in site_mods]),len(kpy_nh))
cA=(cH[0]+cN[0], cH[1]+cN[1])

from collections import defaultdict
_q = defaultdict(int)
for _s in ks:
    if _s in site_mods: _q[_s[0]] += 1
_cn = defaultdict(int); _cm = defaultdict(int)
for (_a, _p) in site_mods:
    if _a in _q:
        _cn[_a] += 1
        if len(site_mods[(_a, _p)]) >= 2: _cm[_a] += 1
def exp_D(accs):
    return sum(_q[a] * _cm[a] / _cn[a] for a in _q if a in accs)
EXP_H = exp_D(hist_acc); EXP_N = exp_D(set(_q) - hist_acc); EXP_ALL = EXP_H + EXP_N
print("D expectations: histone %.4f/10 = %.2f%%, non-histone %.4f/13 = %.2f%%, overall %.4f/23 = %.2f%%" % (
    EXP_H, 100*EXP_H/10, EXP_N, 100*EXP_N/13, EXP_ALL, 100*EXP_ALL/23))

rows=[("A  overall",*mA,14754/66790,"1.1×10$^{-5}$",""),
      ("B  histone",*mH,371/756,"0.0089",""),
      ("B  non-histone",*mN,14383/66034,"0.044",""),
      ("D  histone",*mH,EXP_H/10,"0.351",""),
      ("D  non-histone",*mN,EXP_N/13,"0.293",""),
      ("D  overall",*mA,EXP_ALL/23,"0.224","2.60 (0.60–10.25)")]

fig=plt.figure(figsize=(7.2,4.45))
ax0=fig.add_axes([0.02,0.775,0.96,0.215])
ax0.set_xlim(0,100); ax0.set_ylim(0,10); ax0.axis("off")
ax0.text(0,9.9,"a   How each reference design samples lysines",fontsize=7.8,fontweight="bold",va="top")
def ticks(ax,x0,ymid,w,n,inc):
    for i in range(n):
        x=x0+w*(i+0.5)/n
        ax.plot([x,x],[ymid-0.46,ymid+0.46],color=BLUE if inc[i] else "#D9D9D9",
                lw=1.6 if inc[i] else 0.9,solid_capstyle="butt",zorder=3)
def bar(ax,x0,y,w,h=0.95):
    ax.add_patch(FancyBboxPatch((x0,y),w,h,boxstyle="round,pad=0.10,rounding_size=0.22",
                                fc="#E9F2F8",ec="#A9BECB",lw=0.6,zorder=2))
W=20.0; X=[2.0,27.0,52.0,77.0]
def label(i,letter,name):
    ax0.text(X[i],7.7,letter,fontsize=7.4,fontweight="bold")
    ax0.text(X[i]+2.8,7.7,name,fontsize=6.6)
label(0,"A","pooled")
for yy in (5.9,4.8,3.7):
    bar(ax0,X[0],yy,W); ticks(ax0,X[0],yy+0.475,W,11,[True]*11)
label(1,"B","class-stratified")
bar(ax0,X[1],5.9,W); ticks(ax0,X[1],6.375,W,14,[True]*14)
bar(ax0,X[1],3.7,W); ticks(ax0,X[1],4.175,W,9,[True,False,True,False,True,False,True,False,True])
label(2,"C","coverage")
bar(ax0,X[2],4.8,W); ticks(ax0,X[2],5.275,W,12,[True]*12)
label(3,"D","co-annotation")
bar(ax0,X[3],4.8,W); ticks(ax0,X[3],5.275,W,12,[True,False,False,True,False,True,False,False,True,False,False,True])
ax0.text(X[0],1.9,"filled ticks = lysines entering the comparison set;  pale ticks = excluded",fontsize=6.4,color=GREY)

gs=fig.add_gridspec(2,1,height_ratios=[2.05,0.95],hspace=0.62,left=0.115,right=0.615,top=0.735,bottom=0.095)

axb=fig.add_subplot(gs[0])
ys=np.arange(len(rows))[::-1]
tr=axb.get_yaxis_transform()
for y,(lab,k,n,exp,pt,orc) in zip(ys,rows):
    o,lo,hi=wilson(k,n); bold=(y==ys[-1])
    axb.plot([exp*100,o*100],[y,y],color=LT,lw=0.9 if bold else 0.8,zorder=1)
    axb.plot(exp*100,y,"o",mfc="white",mec=GREY,ms=4.4 if bold else 4.0,mew=0.9,zorder=2)
    axb.plot(o*100,y,"o",color=BLUE,ms=6.0 if bold else 5.2,zorder=3)
    axb.errorbar(o*100,y,xerr=[[o*100-lo*100],[hi*100-o*100]],color=BLUE,lw=0.9 if bold else 0.8,capsize=1.6,zorder=3)
    col="#222222" if bold else GREY
    w="bold" if bold else "normal"
    axb.text(1.03,y,"%d/%d"%(k,n),transform=tr,va="center",fontsize=6.5,color=col,fontweight=w)
    axb.text(1.15,y,pt,transform=tr,va="center",fontsize=6.5,color=col,fontweight=w)
    axb.text(1.275,y,"%+.1f"%((o-exp)*100),transform=tr,va="center",fontsize=6.5,color=col,fontweight=w)
    if orc: axb.text(1.40,y,orc,transform=tr,va="center",fontsize=6.5,color="#222222",fontweight="bold")
top=ys[0]+0.85
axb.text(1.03,top,"sites",transform=tr,fontsize=6.0,color=GREY,va="bottom")
axb.text(1.15,top,"P",transform=tr,fontsize=6.0,color=GREY,va="bottom",style="italic")
axb.text(1.275,top,"Δ (pp)",transform=tr,fontsize=6.0,color=GREY,va="bottom",style="italic")
axb.text(1.40,top,"OR (95% CI)",transform=tr,fontsize=6.0,color=GREY,va="bottom",style="italic")
axb.set_yticks(ys); axb.set_yticklabels([r[0] for r in rows],fontsize=6.6)
axb.get_yticklabels()[-1].set_fontweight("bold")
axb.set_xlim(0,100); axb.set_xticks([0,25,50,75,100]); axb.set_ylim(-0.9,len(rows)-0.1)
axb.set_xlabel("Multi-modified, % of catalogued Kpy sites")
axb.set_title("b   Observed vs expected",loc="left")
axb.axvline(22.1,color=RED,ls=(0,(3,2)),lw=0.7,zorder=0)
h=[Line2D([0],[0],marker="o",ls="",mfc=BLUE,mec=BLUE,ms=4.2,label="observed"),
   Line2D([0],[0],marker="o",ls="",mfc="white",mec=GREY,ms=4.2,mew=0.9,label="expected"),
   Line2D([0],[0],color=LT,lw=1.0,label="shift, expected to observed"),
   Line2D([0],[0],color=RED,ls=(0,(3,2)),lw=0.8,label="pooled baseline 22.1%")]
axb.legend(handles=h,loc="upper left",bbox_to_anchor=(-0.01,-0.215),ncol=4,frameon=False,fontsize=6.1,
           handlelength=1.4,columnspacing=0.9,handletextpad=0.45)

axd=fig.add_subplot(gs[1])
cov=[("all Kpy sites",*cA,23.9,0.275),("histone",*cH,None,None),("non-histone",*cN,None,None)]
ysc=[2,1,0]
for i,(lab,k,n,expp,pv) in zip(ysc,cov):
    o,lo,hi=wilson(k,n)
    axd.plot(o*100,i,"o",color=BLUE,ms=5.2)
    axd.errorbar(o*100,i,xerr=[[o*100-lo*100],[hi*100-o*100]],color=BLUE,lw=0.8,capsize=1.6)
    if expp is not None:
        axd.plot(expp,i,"o",mfc="white",mec=GREY,ms=4.2,mew=0.9,zorder=2)
        axd.plot([min(expp,o*100),max(expp,o*100)],[i,i],color=LT,lw=0.8,zorder=1)
    trd=axd.get_yaxis_transform()
    axd.text(1.03,i,"%d/%d"%(k,n),transform=trd,va="center",fontsize=6.5,color=GREY)
    if pv is not None: axd.text(1.15,i,"0.275",transform=trd,va="center",fontsize=6.5,color=GREY)
axd.text(1.03,2.65,"sites",transform=axd.get_yaxis_transform(),fontsize=6.0,color=GREY,va="bottom")
axd.text(1.15,2.65,"P",transform=axd.get_yaxis_transform(),fontsize=6.0,color=GREY,va="bottom",style="italic")
axd.set_yticks(ysc); axd.set_yticklabels([c[0] for c in cov],fontsize=6.6)
axd.set_xlim(0,100); axd.set_xticks([0,25,50,75,100]); axd.set_ylim(-0.7,2.9)
axd.set_xlabel("Kpy sites catalogued at all (%)")
axd.set_title("c   Within-protein coverage",loc="left")

axd.text(24.6,2.28,"expected 23.9%",ha="left",fontsize=6.0,color=RED,va="bottom")
pass

fig.savefig(os.path.join(OUT,"Fig1_reference_sets.png"),dpi=300)
import tempfile
try:
    fig.savefig(os.path.join(OUT,"Fig1_reference_sets.pdf"))
except PermissionError:
    tmp=os.path.join(OUT,"Fig1_reference_sets_v2.tmp.pdf"); fig.savefig(tmp); print("pdf locked; wrote", tmp)
fig.savefig(os.path.join(OUT,"Fig1_reference_sets.svg"))
os.makedirs(SUB, exist_ok=True)
fig.savefig(os.path.join(SUB,"Fig1.pdf"))
fig.savefig(os.path.join(SUB,"Fig1.tif"), dpi=600, pil_kwargs={"compression":"tiff_lzw"})
print("written v7")
