import re,sys,urllib.request,random
from datetime import date
user=sys.argv[1] if len(sys.argv)>1 else "KeS1Ke"
html=urllib.request.urlopen(urllib.request.Request(f"https://github.com/users/{user}/contributions",headers={"User-Agent":"Mozilla/5.0"})).read().decode()
cells=re.findall(r'data-date="(\d{4}-\d{2}-\d{2})" id="contribution-day-component-(\d+)-(\d+)" data-level="(\d)"',html)
data={}
for d,row,col,lvl in cells: data[(int(col),int(row))]=(d,int(lvl))
cols=max(c for c,r in data)+1
def make(dark):
    bg="transparent"; txt="#8b949e" if dark else "#57606a"
    palette=["#161b22","#0e4429","#006d32","#26a641","#39d353"] if dark else ["#ebedf0","#9be9a8","#40c463","#30a14e","#216e39"]
    import colorsys,datetime
    hue=(datetime.date.today().toordinal()%360)/360
    def col(f):
        r,g,b=colorsys.hsv_to_rgb((hue+f*0.12)%1,0.85,0.95);return f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}"
    snake=col(0); cell=11; gap=3; step=cell+gap; ox=34; oy=22
    W=ox+cols*step+8; H=oy+7*step+18
    rng=random.Random()
    targets=[k for k,v in data.items() if v[1]>0]
    rng.shuffle(targets)
    order=[]; cur=(0,3)
    # random greedy tour: pick among 5 nearest remaining targets, walk Manhattan steps
    remaining=set(targets)
    while remaining:
        near=sorted(remaining,key=lambda k:abs(k[0]-cur[0])+abs(k[1]-cur[1]))[:5]
        nxt=rng.choice(near); remaining.discard(nxt)
        c,r=cur
        while (c,r)!=nxt:
            moves=[]
            if c<nxt[0]: moves.append((c+1,r))
            if c>nxt[0]: moves.append((c-1,r))
            if r<nxt[1]: moves.append((c,r+1))
            if r>nxt[1]: moves.append((c,r-1))
            c,r=rng.choice(moves); order.append((c,r))
        cur=nxt
    # dedupe consecutive
    order=[k for i,k in enumerate(order) if i==0 or k!=order[i-1]]
    dur=max(24,len(order)*0.09)
    rects=""; 
    first={k:i for i,k in enumerate(order)}
    for (c,r) in data:
        i=first.get((c,r),len(order))
        d,lvl=data[(c,r)]; x=ox+c*step; y=oy+r*step
        t=i/len(order)
        if lvl>0:
            rects+=f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{palette[lvl]}"><animate attributeName="fill" values="{palette[lvl]};{palette[lvl]};{palette[0]};{palette[0]}" keyTimes="0;{t:.3f};{min(t+0.004,1):.3f};1" dur="{dur}s" repeatCount="indefinite"/></rect>'
        else:
            rects+=f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{palette[0]}"/>'
    path="M"+" L".join(f"{ox+c*step+cell/2} {oy+r*step+cell/2}" for c,r in order)
    months=""; seen=set()
    for c in range(cols):
        if (c,0) in data:
            d=date.fromisoformat(data[(c,0)][0])
            if d.month not in seen and d.day<=7:
                seen.add(d.month); months+=f'<text x="{ox+c*step}" y="13" fill="{txt}" font-size="10" font-family="sans-serif">{d.strftime("%b")}</text>'
    days="".join(f'<text x="2" y="{oy+r*step+10}" fill="{txt}" font-size="10" font-family="sans-serif">{n}</text>' for r,n in [(1,"Mon"),(3,"Wed"),(5,"Fri")])
    legend="".join(f'<rect x="{W-118+i*step}" y="{H-14}" width="{cell}" height="{cell}" rx="2" fill="{palette[i]}"/>' for i in range(5))
    legend=f'<text x="{W-146}" y="{H-4}" fill="{txt}" font-size="10" font-family="sans-serif">Less</text>'+legend+f'<text x="{W-40}" y="{H-4}" fill="{txt}" font-size="10" font-family="sans-serif">More</text>'
    segs=""
    for k in range(10):
        segs+=f'<circle r="{6-k*0.7:.1f}" fill="{col(k/10)}" opacity="{1-k*0.07:.2f}"><animateMotion dur="{dur}s" begin="{-k*0.18:.2f}s" repeatCount="indefinite" path="{path}"/></circle>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{months}{days}{rects}{segs}{legend}</svg>'
open("snake-dark.svg","w").write(make(True)); open("snake.svg","w").write(make(False))
print("cols",cols,"cells",len(data))
