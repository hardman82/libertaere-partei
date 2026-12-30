#!/usr/bin/env python3
"""LP-Bilder und Text-Reels rendern.
  python3 lp_render.py bild  auftrag.json ausgabe.png
  python3 lp_render.py serie auftrag.json ordner/      (eine PNG pro Szene)
  python3 lp_render.py reel  auftrag.json ausgabe.mp4  (animiert, stumme Tonspur)
auftrag.json: {"format":"4x5|9x16|1x1","szenen":[{...}]}; bei "bild" reicht eine Szene.
Szene: {"typ":"aussage|zahl|bild|anlass|position|spruch|parolen|schluss", "kicker","titel","text","quelle",
  "zahl", "autor", "foto","legende","termin","rubrik","qr", "datum","vorlagen":[{"titel","text","parole":"JA|NEIN|FREI"}], "sekunden":3}
"qr" ist eine Webadresse und zeichnet einen QR-Code (braucht: pip install segno).
*Wort* im Titel wird gelb markiert, | erzwingt einen Zeilenumbruch."""
import sys,json,re,html,base64,pathlib,subprocess,tempfile,mimetypes
from playwright.sync_api import sync_playwright
A=pathlib.Path(__file__).resolve().parent.parent/"assets"
SIZES={"4x5":(1080,1350),"9x16":(1080,1920),"1x1":(1080,1080)}
FPS=25
def uri(p):
    p=pathlib.Path(p);m={".svg":"image/svg+xml",".woff2":"font/woff2"}.get(p.suffix) or mimetypes.guess_type(p)[0]
    return f"data:{m};base64,"+base64.b64encode(p.read_bytes()).decode()
def qr(url,px,x,y):
    if not url: return ""
    import segno,io
    b=io.BytesIO();segno.make(url,error="m").save(b,kind="svg",scale=10,border=2,dark="#000",light="#fff")
    return f'<img style="position:absolute;left:{x}px;top:{y}px;width:{px}px" src="data:image/svg+xml;base64,{base64.b64encode(b.getvalue()).decode()}">'
def t(s):
    s=html.escape(s or "").replace("|","<br>")
    return re.sub(r"\*(.+?)\*",r"<mark>\1</mark>",s)
CSS="""@font-face{font-family:Nunito;src:url(%s);font-weight:200 1000}
*{box-sizing:border-box;margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden;position:relative;background:#fff;color:#000;font-family:Nunito,sans-serif}
.panel{position:absolute;width:2200px;height:3000px;background:#FFD200;transform-origin:0 0;transform:rotate(-11deg)}
.foto{position:absolute;left:0;top:0;background-size:cover;background-position:center 20%%}
.auf{position:absolute;font-weight:600}.logo{position:absolute;left:64px;width:330px}
.in{position:absolute;left:64px;display:flex;flex-direction:column}
.k{font-weight:800;font-size:36px;line-height:1.25;margin-bottom:22px}h1{font-weight:800;line-height:1.1;letter-spacing:-.01em}
mark{background:linear-gradient(transparent 17%%,#FFD200 17%%,#FFD200 88%%,transparent 88%%);color:inherit;padding:0 .12em;margin:0 -.04em;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.g{color:#FFD200}.fuss{position:absolute;left:0;right:0;background:#000;color:#fff;font-weight:600;font-size:29px;line-height:1.35}.fuss>*{position:absolute}.x{font-weight:600;font-size:38px;line-height:1.35;margin-top:30px}.z{font-weight:900;line-height:1;letter-spacing:-.02em}
.q{position:absolute;left:64px;font-size:24px;font-weight:600;color:#666}
.v{display:grid;grid-template-columns:1fr 170px;gap:8px 28px;align-items:center;margin-bottom:46px}.v b{font-size:46px;font-weight:800;line-height:1.15}.v p{grid-column:1;font-size:27px;font-weight:600;line-height:1.3}
.v i{font-style:normal;grid-column:2;grid-row:1;color:#fff;font-weight:800;font-size:40px;text-align:center;padding:12px 0}.JA{background:#00BF63}.NEIN{background:#FF3131}.FREI{background:#000}"""
JS="""()=>{document.querySelectorAll('[data-fit]').forEach(e=>{const[mh,mx]=e.dataset.fit.split(',').map(Number);let s=mx;e.style.fontSize=s+'px';
while(s>30&&(e.scrollHeight>mh||e.scrollWidth>e.clientWidth+1)){s-=2;e.style.fontSize=s+'px'}})
const b=[];document.querySelectorAll('.in').forEach(e=>{const r=e.getBoundingClientRect(),m=+e.dataset.max;if(r.bottom>m+1)b.push('Text zu lang: '+Math.round(r.bottom-m)+' px')});return b}"""
ANIM="""t=>{const ease=x=>1-Math.pow(1-Math.min(1,Math.max(0,x)),3);
const p=document.querySelector('.panel');if(p){const e=ease(t/.55);p.style.transform=`translateX(${(1-e)*900}px) rotate(-11deg)`}
document.querySelectorAll('.an').forEach((e,i)=>{const q=ease((t-.25-i*.22)/.5);e.style.opacity=q;e.style.transform=`translateY(${(1-q)*46}px)`})}"""
def page(s,fmt):
    W,H=SIZES[fmt];r=fmt=="9x16";typ=s.get("typ","aussage")
    top=250 if r else 56; bot=H-(430 if r else 64)       # Reel: Bedienelemente freihalten
    y0=top+(230 if r else 230)
    if fmt=="1x1": y0=top+190
    k=f'<div class="k an">{t(s.get("kicker"))}</div>' if s.get("kicker") else ""
    x=f'<div class="x an">{t(s.get("text"))}</div>' if s.get("text") else ""
    q=f'<div class="q" style="top:{bot-30}px;width:560px">{t(s["quelle"])}</div>' if s.get("quelle") else ""
    url='www.libertaere-partei.ch';span=bot-y0
    if typ in("aussage","zahl"):
        px,py=600,bot-(300 if fmt!="1x1" else 190)
        panel=f'<div class="panel" style="left:{px}px;top:{py}px"><div class="auf" style="left:54px;top:46px;font-size:33px;font-weight:800">{url}</div></div>'
        mx=py-y0-(150 if s.get("text") else 20)
        if typ=="aussage": c=f'{k}<h1 class="an" data-fit="{max(160,mx-(70 if k else 0)-(90 if x else 0))},112">{t(s["titel"])}</h1>{x}'
        else: c=f'{k}<div class="z an" data-fit="330,300" style="white-space:nowrap"><mark>{t(s["zahl"])}</mark></div><h1 class="an" data-fit="{max(120,mx-430)},64" style="margin-top:34px">{t(s.get("titel"))}</h1>{x}'
        box=f"width:{W-128}px";mxb=bot-50
    elif typ=="bild":
        px,py=(500,top+300) if fmt!="1x1" else (580,150)
        ph=640 if r else (520 if fmt=="4x5" else 440)
        ft=f'<div class="foto" style="width:900px;height:{ph}px;background-image:url({uri(s["foto"])});background-size:{W-px+230}px auto;background-repeat:no-repeat;background-position:0 30%"></div>' if s.get("foto") else ""
        ft=ft.replace(f"background-size:{W-px+230}px auto",f"width:{W-px+130}px;background-size:cover")
        panel=f'<div class="panel" style="left:{px}px;top:{py}px">{ft}<div class="auf" style="left:34px;top:{ph+18}px;font-size:30px;line-height:1.3">{t(s.get("legende"))}<br><b style="font-size:27px">{url}</b></div></div>'
        c=f'{k}<h1 class="an" data-fit="{int(span*.5)},84">{t(s["titel"])}</h1>'+x.replace('class="x','style="font-size:33px" class="x')
        y0=py+(150 if fmt!="1x1" else 110);box=f"width:{px-64-10}px";mxb=bot-50
    elif typ in("anlass","position"):
        # Masse aus den Canva-Vorlagen (1200 px): Ecke 662/163, Titel 75, Rubrik 43, Termin 45, Text 32
        foto=s.get("foto");px,py=(596,166) if fmt=="1x1" else ((570,top+190) if not r else (560,top+170))
        ph=(440 if fmt=="1x1" else 520 if not r else 620) if foto else 0
        ft=f'<div class="foto" style="width:{W-px+130}px;height:{ph}px;background-image:url({uri(foto)})"></div>' if foto else ""
        ru=f'<div class="auf" style="left:46px;top:26px;font-size:40px;font-weight:800">{t(s["rubrik"])}</div>' if s.get("rubrik") and not foto else ""
        qs=230;qy=ph+(44 if foto else 330)
        code=qr(s.get("qr"),qs,(60 if foto else 66),qy)
        ly=qy+qs+8 if s.get("qr") else ph+22+(80 if ru else 0)
        lg=f'{t(s["legende"])}<br>' if s.get("legende") else ""
        panel=f'<div class="panel" style="left:{px}px;top:{py}px">{ft}{ru}{code}<div class="auf" style="left:46px;top:{ly}px;font-size:25px;line-height:1.35">{lg}{url}</div></div>'
        y0=top+(230 if fmt=="1x1" else 300 if not r else 330)
        k=k.replace("margin-bottom:22px","")
        te=f'<div class="an" style="font-weight:600;font-size:39px;line-height:1.35;margin-top:34px">{t(s.get("termin"))}</div>' if s.get("termin") else ""
        x=f'<div class="an" style="font-weight:600;font-size:{29 if fmt=="1x1" else 34}px;line-height:1.4;margin-top:34px">{t(s.get("text"))}</div>' if s.get("text") else ""
        c=f'{k}<h1 class="g an" data-fit="{250 if fmt=="1x1" else 330},{70 if fmt=="1x1" else 74}">{t(s["titel"])}</h1>{te}{x}'
        box=f"width:{px-64+(36 if fmt=='1x1' else 50)}px";mxb=bot
    elif typ=="spruch":
        # Vorlage LP-SoMe-quadratisch: weisse Fläche, schwarzer Balken unten. Im Reel bleibt der Balken über den Bedienelementen.
        fh=128;fy=(H-fh) if not r else bot-fh
        panel=f'<div style="position:absolute;inset:0;border:5px solid #000"></div><div class="fuss" style="top:{fy}px;height:{H-fy}px"><span style="left:30px;top:25px">linktr.ee/lpch<br>libertaere-partei.ch</span><span style="left:50%;top:25px;transform:translateX(-50%);text-align:center">nöd haue<br>nöd chlaue</span><img style="right:28px;top:16px;width:200px" src="{uri(A/"logo-dunkel.svg")}"></div>'
        oy=(90 if not r else 300)
        a=f'<div class="x an" style="text-align:right">{t(s["autor"])}</div>' if s.get("autor") else ""
        c=f'<h1 class="an" data-fit="{fy-oy-(180 if a else 90)},{92 if fmt=="1x1" else 104}" style="line-height:1.2">{t(s["titel"])}</h1>{a}'
        y0=oy;box=f"width:{W-128}px;height:{fy-oy-60}px;justify-content:center";mxb=fy-30
    elif typ=="parolen":
        px,py=520,top+130
        panel=f'<div class="panel" style="left:{px}px;top:{py}px"><div class="auf" style="left:70px;top:34px;font-size:40px;font-weight:800;line-height:1.35">{t(s.get("datum"))}</div></div>'
        y0=top+(360 if fmt!="1x1" else 300)
        c="".join(f'<div class="v an"><b>{t(v["titel"])}</b><i class="{v["parole"]}">{v["parole"]}</i><p>{t(v.get("text"))}</p></div>' for v in s["vorlagen"])
        box=f"width:{W-128}px";mxb=bot-40
    else:
        px,py=-260,int(H*(.64 if fmt=='1x1' else .52))
        panel=f'<div class="panel" style="left:{px}px;top:{py}px"></div>'
        c=f'<h1 class="an" data-fit="{int(H*.24)},104">{t(s.get("titel","Wir lieben Freiheit."))}</h1>'
        q=f'<div class="an" style="position:absolute;left:64px;top:{int(H*(.70 if fmt=='1x1' else .60))}px;width:{W-128}px;font-weight:800;font-size:46px;line-height:1.35">{t(s.get("text","Mach mit!"))}<br>{url}</div>'
        box=f"width:{W-128}px";mxb=py-60
    return f'<!doctype html><meta charset=utf-8><style>{CSS%(uri(A/"nunito.woff2"),W,H)}</style>{panel}{"" if typ=="spruch" else f'<img class="logo" style="top:{top}px" src="{uri(A/"logo-hell.svg")}">'}<div class="in" data-max="{mxb}" style="top:{y0}px;{box}">{c}</div>{q}'
def main():
    mode,job,out=sys.argv[1:4];j=json.load(open(job));fmt=j.get("format","9x16" if mode=="reel" else "4x5");W,H=SIZES[fmt];warn=[]
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page(viewport={"width":W,"height":H})
        def load(s):
            g.set_content(page(s,fmt));g.evaluate("document.fonts.ready");warn.extend(f'{s.get("typ")}: {w}' for w in g.evaluate(JS))
        if mode=="reel":
            ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","image2pipe","-framerate",str(FPS),"-c:v","mjpeg","-i","-","-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-shortest","-vf","format=yuv420p","-c:v","libx264","-crf","17","-c:a","aac","-movflags","+faststart",out],stdin=subprocess.PIPE)
            for i,s in enumerate(j["szenen"]):
                load(s);n=int(s.get("sekunden",3)*FPS);last=None
                for f in range(n):
                    tt=f/FPS+(9 if i==0 else 0)          # erste Szene steht sofort: sie ist das Titelbild
                    if last is None or (i>0 and tt<2.2): g.evaluate(ANIM,tt);last=g.screenshot(type="jpeg",quality=95)
                    ff.stdin.write(last)
            ff.stdin.close();ff.wait()
        else:
            o=pathlib.Path(out)
            if mode=="serie": o.mkdir(parents=True,exist_ok=True)
            for i,s in enumerate(j["szenen"] if mode=="serie" else j["szenen"][:1],1):
                load(s);g.screenshot(path=str(o/f"{i:02d}.png") if mode=="serie" else out)
        b.close()
    print("\n".join("WARNUNG "+w for w in warn) or "OK")
main()
