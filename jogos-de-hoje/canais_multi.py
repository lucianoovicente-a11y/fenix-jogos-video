#!/usr/bin/env python3
# Canal de TV por jogo a partir de 3 fontes abertas (Veja, Bolavip, Lance).
# Regra: mostra so os canais listados por 2+ fontes; se alguma fonte que lista canais nao coincide em nenhum (divergencia conhecida) ou o jogo e ambiguo, fica sem canal.
# Qualquer divergencia entre fontes, ou so 1 fonte, = jogo sem canal. Nunca usa mapa padrao por liga.
# Uso: python3 canais_multi.py AAAA-MM-DD catalogo.json saida.json
import json,re,sys,html,datetime,unicodedata,difflib,urllib.request
from zoneinfo import ZoneInfo
data=datetime.date.fromisoformat(sys.argv[1]); cat=json.load(open(sys.argv[2])); out=sys.argv[3]
DS=["segunda-feira","terca","quarta","quinta","sexta","sabado","domingo"]
DL=["segunda-feira","terca-feira","quarta-feira","quinta-feira","sexta-feira","sabado","domingo"]
MS=["janeiro","fevereiro","marco","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"]
URLS={
 "veja":f"https://veja.abril.com.br/esporte/jogos-de-hoje-{DS[data.weekday()]}-{data.day}-de-{MS[data.month-1]}-onde-assistir-futebol-ao-vivo-e-horarios/",
 "bolavip":f"https://br.bolavip.com/futebol/jogos-de-hoje-{data:%d-%m-%Y}-futebol-na-tv",
 "lance":f"https://www.lance.com.br/onde-assistir/jogos-de-hoje-quem-joga-no-futebol-e-onde-assistir-ao-vivo-{DL[data.weekday()]}-{data:%d-%m-%Y}.html",
}
def norm(s):
    s=unicodedata.normalize("NFD",s).encode("ascii","ignore").decode().lower()
    s=re.sub(r"\b(fc|cf|sc|ac|as|club|de|do|da|united|city)\b"," ",s); return re.sub(r"[^a-z0-9]","",s)
def sim(a,b):
    a,b=norm(a),norm(b)
    if a==b: return 1.0
    if len(min(a,b,key=len))>=5 and (a.startswith(b) or b.startswith(a)): return 0.9
    return difflib.SequenceMatcher(None,a,b).ratio()
def lines(url):
    h=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=30).read().decode("utf-8","ignore")
    h=re.sub(r"(?s)<(script|style).*?</\1>","",h)
    return [x.strip() for x in html.unescape(re.sub(r"<[^>]+>","\n",h)).split("\n") if x.strip()]
def chlist(s):
    s=re.sub(r"^[A-Z]{2}\s*[–-]\s*","",s.strip())  # sobra do nome do time (ex: Atletico-GO)
    parts=re.split(r"\s*(?:,| e | & |/)\s*",s,flags=re.I)
    return [(norm(p),re.sub(r"\s+"," ",p.strip())) for p in parts if norm(p)]
HDR=lambda x: len(x)<70 and not re.search(r"\d{1,2}h\d{0,2}\s*[–-]?\s",x) and not x.endswith(".") and not x.endswith(",") and not x.isupper()
def parse(src,T):
    rows=[];sec=""
    if src=="veja":
        for x in T:
            m=re.match(r"^(\d{1,2})h(\d{2})?\s*[–-]\s*(.+?)\s+x\s+(.+?)\s*[–-]\s*(.+)$",x)
            if m: rows.append((int(m[1])*60+int(m[2] or 0),m[3],m[4],m[5],sec))
            elif HDR(x): sec=x
    elif src=="bolavip":
        for x in T:
            m=re.match(r"^(\d{1,2})h(\d{2})?\s+(.+?)\s+x\s+(.+?)\s+[–-]\s+(.+)$",x)
            if m: rows.append((int(m[1])*60+int(m[2] or 0),m[3],m[4],m[5],sec))
            elif HDR(x): sec=x
    else: # lance: "17h – A x B", "Onde assistir:", canais...
        i=0
        while i<len(T):
            x=T[i]; m=re.match(r"^(\d{1,2})h(\d{2})?\s*[–-]\s*(.+?)\s+x\s+(.+)$",x)
            if m and i+1<len(T) and T[i+1].lower().startswith("onde assistir"):
                j=i+2;ch=[]
                while j<len(T) and not re.match(r"^\d{1,2}h",T[j]) and len(T[j])<40 and T[j].lower()!="onde assistir:" :
                    ch.append(T[j]); j+=1
                    if len(ch)>8: break
                # corta no primeiro item que parece titulo de liga seguido de linha de jogo
                clean=[];
                for k,c in enumerate(ch):
                    nxt=T[i+2+k+1] if i+2+k+1<len(T) else ""
                    if re.match(r"^\d{1,2}h",nxt) and c.lower() not in ("e",) and clean and clean[-1].lower()!="e": break
                    clean.append(c)
                s=" ".join(c if c.lower()!="e" else "e" for c in clean)
                rows.append((int(m[1])*60+int(m[2] or 0),m[3],m[4],s,sec)); i=j; continue
            elif HDR(x) and not x.lower().startswith("onde assistir"): sec=x
            i+=1
    return rows
FLAG=re.compile(r"feminin|femenin|women|\bsub[- ]?\d+|\bu\d{2}\b|juvenil|junior|reservas",re.I)
brt=ZoneInfo("America/Sao_Paulo"); SRC={}; log=[]
for s,u in URLS.items():
    try: SRC[s]=parse(s,lines(u)); print(s,"linhas",len(SRC[s]),u)
    except Exception as e: print(s,"INDISPONIVEL",e); SRC[s]=None
res={}
for f in cat["fixtures"]:
    dt=datetime.datetime.fromisoformat(f["date"].replace("Z","+00:00")).astimezone(brt)
    if dt.date()!=data: continue
    mi=dt.hour*60+dt.minute; h_,a_=f["home_team"]["name"],f["away_team"]["name"]; k=h_+"|"+a_
    fl=bool(FLAG.search(h_+" "+a_+" "+f["league_name"])); got={}
    for s,rows in SRC.items():
        if not rows: continue
        ok=[]
        for (t,x,y,c,sc) in rows:
            if abs(t-mi)>10: continue
            s1,s2=sim(h_,x),sim(a_,y)
            if min(s1,s2)<0.75: continue
            if fl!=bool(FLAG.search(x+" "+y+" "+sc)): continue
            ok.append((c,min(s1,s2)))
        if len(ok)==1 and ok[0][0].strip(): got[s]=ok[0][0]
        elif len(ok)>1: got[s]=None  # ambiguo nessa fonte
    amb=[s for s,c in got.items() if c is None]
    L={s:chlist(c) for s,c in got.items() if c}
    cnt={}; label={}
    for s in ("veja","bolavip","lance"):
        for n,lab in L.get(s,[]):
            cnt.setdefault(n,set()).add(s); label.setdefault(n,lab)
    conf=[n for n in label if len(cnt[n])>=2]  # canal listado por 2+ fontes
    diverge=[s for s,l in L.items() if conf and not ({n for n,_ in l}&set(conf))]
    if conf and not amb and not diverge: res[k]=" E ".join(label[n] for n in conf).upper()
    else: log.append(f"SEM CANAL {k}: fontes={ {s:(c or 'ambiguo') for s,c in got.items()} } diverge={diverge}")
json.dump(res,open(out,"w"),ensure_ascii=False,indent=0)
print("jogos com canal (2+ fontes concordantes):",len(res)); [print(l) for l in log]
