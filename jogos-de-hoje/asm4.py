# v4: SEM piscar. Uma tela estavel por jogo; cada jogo ENTRA deslizando (xfade slideleft 0.8 s) e fica parado 5.5 s. Tela final 15 s. Grupos de 6 com costura sem corte.
import json, subprocess, os, sys
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); FR=HERE+"/frames"; FPS=30; T=0.8; G=6; HOLD=5.5
man=[(i,d) for i,d in json.load(open(FR+"/manifest.json")) if "_pre" not in i]
pages=[(img, 15.0+T if "final" in img else HOLD+T) for img,d in man]
def clip(img,d):
    c=img.replace(".png",f"_{d:.1f}.mp4"); sp=img.replace(".png","_s.png")
    if not os.path.exists(sp): Image.open(img).convert("RGB").resize((540,960),Image.LANCZOS).save(sp)
    if not os.path.exists(c):
        subprocess.run(["ffmpeg","-y","-v","error","-nostdin","-loop","1","-i",sp,"-t",f"{d:.2f}","-vf",f"scale=540:960,setsar=1,fps={FPS},format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","22","-pix_fmt","yuv420p",c],check=True)
    return c
parts=[]
for gi in range(0,len(pages),G):
    g=pages[gi:gi+G+1]; last=gi+G>=len(pages)
    inputs=[];pre=[]
    for i,(img,d) in enumerate(g):
        inputs+=["-i",clip(img,d)]; pre.append(f"[{i}:v]setpts=PTS-STARTPTS[v{i}]")
    chain=[];prev="v0";acc=0.0
    for i in range(1,len(g)):
        acc+=g[i-1][1]-T
        chain.append(f"[{prev}][v{i}]xfade=transition=slideleft:duration={T}:offset={acc:.2f}[x{i}]"); prev=f"x{i}"
    tot=acc+T if not last else sum(d for _,d in g)-T*(len(g)-1)
    out=f"{FR}/g4_{gi//G:02d}.mp4"
    if not os.path.exists(out): subprocess.run(["ffmpeg","-y","-v","error"]+inputs+["-filter_complex",";".join(pre+chain)+f";[{prev}]format=yuv420p[vout]","-map","[vout]","-c:v","libx264","-preset","veryfast","-crf","24","-r",str(FPS),"-pix_fmt","yuv420p","-t",f"{tot:.2f}",out],check=True)
    parts.append(out); print(gi,round(tot,1),flush=True)
open(FR+"/l4.txt","w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",FR+"/l4.txt","-c","copy",FR+"/ciclo4.mp4"],check=True)
out=sys.argv[1] if len(sys.argv)>1 else HERE+"/jogos.mp4"
dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",FR+"/ciclo4.mp4"]).strip())
# teto 15.000.000 B (cap do host V6): bitrate calculado pela duracao, alvo 14.4 MB; audio mono 40k
CAP=15000000; ALVO=14400000; AK=40000
VMIN=90000; VMAX=1500000  # abaixo de VMIN o texto fica ilegivel: falha com diagnostico em vez de publicar
vk=min(VMAX,int((ALVO*8/dur)-AK*1.02))
if vk<VMIN: sys.exit(f"ERRO: duracao {dur:.0f}s exige bitrate de video {vk} < {VMIN}; reduzir jogos/tempo por jogo, nao publicar")
subprocess.run(["ffmpeg","-y","-v","error","-i",FR+"/ciclo4.mp4","-stream_loop","-1","-i",HERE+"/assets/musica_original.mp3","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-profile:v","baseline","-level","3.1","-pix_fmt","yuv420p","-b:v",str(vk),"-maxrate",str(int(vk*1.7)),"-bufsize",str(int(vk*3)),"-af",f"volume=0.40,afade=t=in:st=0:d=1.5,afade=t=out:st={dur-2:.2f}:d=2","-c:a","aac","-b:a",str(AK),"-ac","1","-ar","44100","-t",f"{dur:.2f}","-movflags","+faststart",out],check=True)
sz=os.path.getsize(out); print("tamanho",sz,"bitrate_v",vk)
if sz>CAP: sys.exit(f"ERRO: {sz} B acima do teto {CAP}")
print("video",out,round(dur,1))
