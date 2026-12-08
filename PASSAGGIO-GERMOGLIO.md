# Germoglio: passaggio al Claude Code del computer

Questo file serve a continuare il lavoro su «Germoglio» da Claude Code sul computer di Giorgio.
Leggilo tutto prima di fare qualsiasi cosa. Rispondi sempre in italiano.

## Dove sono le cose

- Repository: `Gioppy999/claude`, branch **`claude/piano-didattico-parentale-8u4b5r`**. Fai `git pull` prima di iniziare.
- `germoglio/`: l'app di **anteprima**.
  - `index.html` è un file unico.
  - `piano.json` contiene le tappe giorno per giorno; `dizionario.json` le parole inglesi.
  - Anteprima pubblicata: https://claude.ai/artifact/NYpnSVXwYWTFeQwdnhHUEg (Giorgio controlla lì ogni modifica).
- `germoglio-sito/`: il **sito vero** su Netlify, https://germoglio-compiti-389af7.netlify.app
  - `costruisci.py` crea `public/index.html` partendo da `../germoglio/index.html` e `sito-pezzi.html`, e copia piano e dizionario.
    - Aggiunge il salvataggio sul server, l'account, i promemoria e `ORDINE_BLOCCATO=true`.
    - Collega la maestra Claude a `/api/claude` e le foto a `/api/foto`.
  - `netlify/functions/claude.mjs`: chiama **Claude Haiku 5.5** (`claude-haiku-5-5`, effort low).
    - Massimo 300 richieste al giorno per famiglia.
    - Legge `ANTHROPIC_API_KEY` dalle variabili d'ambiente di Netlify.
  - `netlify/functions/foto.mjs`: salva le foto in Netlify Blobs (store "foto"), massimo 4 MB.
  - `public/sw.js`: la cache è `germoglio-v6`. Alzala a ogni rilascio che cambia l'app.

## Regole fisse

- Bambina di 9 anni, 4ª elementare, scuola parentale.
- Materie: italiano, matematica, storia, geografia, scienze, inglese. **Mai arte o musica.**
- PIN della sezione Grandi: 2881.
- Ogni modifica va prima fatta e controllata nell'anteprima (`germoglio/`). Solo dopo si rigenera il sito.
- **Non mettere mai chiavi o segreti** in chat, nei commit o nei file.
  - `.famiglia-key` e la chiave privata VAPID restano fuori da git.
  - La chiave Anthropic va **solo** nelle variabili d'ambiente di Netlify.
- Netlify ha il piano gratuito: 300 crediti al mese, e ne restano circa 150 fino al 18 dicembre.
  - **Ogni deploy costa circa 15 crediti: fai un deploy solo.**
- Dopo ogni modifica spiega a Giorgio in italiano, in modo semplice, cosa è cambiato.

## Stato al 8 dicembre 2026

Fatto e già nel branch:
- correzioni più precise;
- l'esempio non si può copiare come risposta;
- in inglese si risponde con frasi complete (173 domande con `frase:true` e `modello`);
- voce femminile e «Più piano» davvero più lento;
- tastiera senza suggerimenti;
- la serie 🔥 in alto e nell'album;
- sito con `/api/claude` (Haiku 5.5) e `/api/foto`.

In corso nella sessione cloud, che lo porterà a termine e farà il push:
- **vacanze di solo ripasso** a Natale (24 dic–6 gen), a Pasqua (25–30 mar 2027) e a giugno (9–30).
  - Gli argomenti nuovi che cadevano nelle vacanze vengono spostati nei giorni di scuola vicini.
  - I fine settimana restano come sono.
- Testo del Cammino (`germoglio/index.html`, intorno alla riga 1162). Oggi dice «tre più leggere nel fine settimana e nelle feste»; diventerà «nelle vacanze si ripassa».

Prima di proseguire, controlla nel `git log` che ci sia il commit sulle vacanze.

## Cosa resta da fare (in ordine)

1. **Chiave API.** Giorgio crea la chiave su https://platform.claude.com/settings/keys con «Continua con una chiave API».
   - La mette su Netlify → sito → Site configuration → Environment variables, come `ANTHROPIC_API_KEY`, con «Contains secret values».
   - Crediti: 223,64 $ di «API credit» che **scadono il 13 dicembre 2026**.
   - I 1000 $ promozionali valgono solo per «modelli e prodotti specifici»: va verificato se coprono Haiku.
   - Se non li coprono, dopo il 13 dicembre bisogna caricare qualche dollaro.
2. **Costruire il sito:**
   ```bash
   cd germoglio-sito
   npm install
   python3 costruisci.py
   ```
3. **Deploy, una volta sola.** Prima serve `npx netlify-cli login` e il collegamento al sito `germoglio-compiti-389af7`.
   ```bash
   npx -y netlify-cli@latest deploy --prod --no-build --dir public --functions netlify/functions
   ```
4. **Prova sul sito vero:**
   - una risposta corretta da Claude, cioè una domanda aperta di storia o una frase inglese;
   - il caricamento di una foto;
   - le tappe bloccate in ordine;
   - il pulsante profilo.
5. Fai il commit e il push sul branch, poi scrivi a Giorgio il resoconto in italiano.

## Nota su Grok

`claude.mjs` usa l'SDK `@anthropic-ai/sdk` con Haiku 5.5. Per passare a Grok (xAI) bisognerebbe riscrivere la funzione e cambiare la variabile d'ambiente.
Il resto dell'app non cambia: si aspetta solo `{risposta}` con dentro il JSON.
Con i crediti Anthropic disponibili conviene restare su Haiku.
