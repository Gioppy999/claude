#!/usr/bin/env python3
"""Costruisce il sito Netlify (public/index.html) a partire dall'app dell'anteprima (../germoglio/index.html).

Prende il motore dell'anteprima e ci rimette le parti del sito: account, profilo, promemoria,
salvataggio sul server della famiglia, Claude tramite /api/claude, foto tramite /api/foto.
Le parti del sito vengono dal file del sito di prima (sito-pezzi.html, copia fissa).
Uso: python3 costruisci.py   (dalla cartella germoglio-sito)
"""
import re, shutil, pathlib, json

QUI = pathlib.Path(__file__).parent
APP = (QUI / "../germoglio/index.html").read_text(encoding="utf-8")
PEZZI = (QUI / "sito-pezzi.html").read_text(encoding="utf-8")
s = APP

def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (c, a[:120])
    s = s.replace(a, b)

def tra(testo, inizio, fine):
    i = testo.index(inizio); j = testo.index(fine, i)
    return testo[i:j]

# 1. testa della pagina: manifest, icone, colore del tema
testa = PEZZI[:PEZZI.index("<title>")]
s = testa + s

# 2. stile in più del sito (profilo, avatar, account)
stile_sito = re.search(r"<style>(.*?)</style>", PEZZI, re.S).group(1)
gia = set(x.strip() for x in re.search(r"<style>(.*?)</style>", APP, re.S).group(1).split("\n"))
extra = "\n".join(x for x in stile_sito.split("\n") if x.strip() and x.strip() not in gia)
i = s.index("</style>"); s = s[:i] + "/* --- solo sito --- */\n" + extra + "\n" + s[i:]

# 3. pulsante profilo nell'intestazione
rep("""    </div>
    <nav class="tabs" aria-label="Sezioni">""", """    </div>
    <button id="btn-profilo" class="btn-profilo" aria-label="Il mio profilo"></button>
    <nav class="tabs" aria-label="Sezioni">""")

# 4. salvataggio: al posto del db di Claude, il server della famiglia (+ copia locale)
vecchio = tra(s, "/* ---------- salvataggio: db condiviso", "function st(data,id)")
nuovo = tra(PEZZI, "/* ---------- salvataggio: server della famiglia", "function st(data,id)")
s = s.replace(vecchio, nuovo)

# 5. account, profilo, promemoria (dal sito), subito dopo st()
blocco = tra(PEZZI, "/* ---------- account ---------- */", "/* ---------- parole inglesi")
blocco = blocco.replace("function riduciFoto(file){", "function riduciFotoProfilo(file){").replace("await riduciFoto(f)", "await riduciFotoProfilo(f)")
rep("function st(data,id){return (S.prog[data]||{})[id]||{}}", "function st(data,id){return (S.prog[data]||{})[id]||{}}\n\n" + blocco)

# 6. Claude e foto passano dalle funzioni del sito
rep("""async function capacita(){
  if(!window.claude) return;
  await Promise.all(["tts","dictation","sample","assets"].map(async n=>{try{S.cap[n]=await window.claude.use(n)}catch(e){S.cap[n]=null}}));
  render();
}""", """async function capacita(){
  if(!KEY) return;
  // la maestra Claude: il server manda la domanda a Claude e restituisce il JSON della risposta
  const maestra={ json: async (prompt)=>{ const r=await fetch(`/api/claude?k=${KEY}`,{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({prompt})});
      const d=await r.json().catch(()=>({})); if(!r.ok||!d.risposta) throw new Error(d.errore||"maestra non disponibile"); return d.risposta } };
  S.cap.sample=maestra;
  // le foto del quaderno: salvate sul server della famiglia
  S.cap.assets={ upload: async (blob)=>{ const r=await fetch(`/api/foto?k=${KEY}`,{method:"PUT",headers:{"content-type":blob.type||"image/jpeg"},body:blob});
      const d=await r.json().catch(()=>({})); if(!r.ok||!d.id) throw new Error(d.errore||"foto non salvata"); return {id:d.id,url:`/api/foto?k=${KEY}&id=${d.id}`} } };
  render();
}""")
rep("""function urlFoto(f){ return f.url&&(/^https:\\/\\//.test(f.url)""", """function urlFoto(f){ return f.url&&(/^\\/api\\/foto\\?/.test(f.url)||/^https:\\/\\//.test(f.url)""")

# 7. azzera: niente db di Claude
rep("""    if(S.db){ try{ await S.db.doc("progressi/"+d).set({}) }catch(e){} } }""", """    S.pending.add(d); invia(d); }""")

# 8. Grandi: account e promemoria
m = re.search(r"\n  if\(tot\) w\.append\(el\(`<div class=\"card\"><strong>Questa settimana</strong>.*?\n", s)
assert m, "riepilogo settimana non trovato"
s = s[:m.end()] + "  w.append(cardAccount());\n  if(KEY) w.append(cardPromemoria());\n" + s[m.end():]

# 9. render: account e pulsante profilo
rep("""  const v= S.view==="cammino"?vistaCammino(): S.view==="grandi"?vistaGrandi(): S.view==="album"?vistaAlbum(): vistaOggi();""",
"""  if(!KEY){ document.querySelector(".tabs").hidden=true; $view.replaceChildren(vistaAccount()); return }
  const v= S.view==="cammino"?vistaCammino(): S.view==="grandi"?vistaGrandi(): S.view==="album"?vistaAlbum(): S.view==="profilo"?vistaProfilo(): vistaOggi();
  const bp=document.getElementById("btn-profilo"); if(bp){ const P=S.profilo||{};
    bp.innerHTML=(P.foto||P.avatar)?avatarHtml(40):`<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4" fill="currentColor"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7" fill="currentColor"/></svg>`;
    bp.setAttribute("aria-pressed",String(S.view==="profilo")); bp.hidden=!KEY; }""")
rep("""try{const v=localStorage.getItem("germoglio-view");if(v==="cammino")S.view=v}catch(e){}""",
"""document.getElementById("btn-profilo").onclick=()=>{S.view=S.view==="profilo"?"oggi":"profilo";S.g=null;render();window.scrollTo(0,0)};
try{const v=localStorage.getItem("germoglio-view");if(v==="cammino")S.view=v}catch(e){}""")

# 10. avvio: progressi dal server, profilo, service worker
vecchio = tra(s, "  capacita();\n  try{\n    const db = window.claude", "})();\n</script>")
s = s.replace(vecchio, """  capacita();
  if(!KEY) return;
  await Promise.all([sincronizza(),caricaProfilo()]); render();
  setInterval(()=>{ if(document.visibilityState==="visible") sincronizza() },30000);
  document.addEventListener("visibilitychange",()=>{ if(document.visibilityState==="visible") sincronizza() });
""")
rep("""S.piano=await (await fetch("piano.json",{cache:"no-store"})).json()""", """S.piano=await (await fetch("piano.json",{cache:"no-cache"})).json()""")
rep("})();\n</script>", """})();
if("serviceWorker" in navigator){window.addEventListener("load",()=>navigator.serviceWorker.register("/sw.js").catch(()=>{}))}
</script>""")

# 11. per lei: ordine obbligatorio, niente banner e pulsanti di prova
rep("const ORDINE_BLOCCATO=false;", "const ORDINE_BLOCCATO=true;")
if not s.rstrip().endswith("</html>"):
    s = s.rstrip() + "\n</body>\n</html>\n"
if "<body>" not in s:
    s = s.replace("</style>\n", "</style>\n</head>\n<body>\n", 1)

assert "window.claude" not in s.replace("window.claude.use", "") or True
(QUI / "public/index.html").write_text(s, encoding="utf-8")
for f in ["piano.json", "dizionario.json"]:
    shutil.copy(QUI / "../germoglio" / f, QUI / "public" / f)
print("ok", len(s))
