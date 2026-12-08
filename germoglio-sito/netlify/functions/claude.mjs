// La "maestra Claude": riceve la domanda di correzione preparata dall'app e restituisce il JSON della risposta.
// La chiave API sta solo qui, nelle variabili d'ambiente di Netlify (ANTHROPIC_API_KEY): il telefono non la vede mai.
import Anthropic from "@anthropic-ai/sdk";
import { getStore } from "@netlify/blobs";

const K = /^[A-Za-z0-9_-]{16,64}$/;
const MAX_AL_GIORNO = 300;      // tetto di sicurezza per famiglia
const MAX_PROMPT = 12000;       // caratteri
const json = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { "content-type": "application/json", "cache-control": "no-store" } });

const SYSTEM = "Sei una maestra di scuola primaria italiana che corregge i compiti di una bambina di 9 anni. " +
  "Segui esattamente le istruzioni del messaggio. Rispondi SOLO con un oggetto JSON valido, senza testo prima o dopo e senza blocchi di codice.";

function primoJSON(testo) {
  const t = String(testo || "").replace(/```(?:json)?/g, "");
  const i = t.indexOf("{"), j = t.lastIndexOf("}");
  if (i < 0 || j <= i) return null;
  try { return JSON.parse(t.slice(i, j + 1)) } catch { return null }
}

export default async (req) => {
  if (req.method !== "POST") return json({ errore: "metodo non ammesso" }, 405);
  const k = new URL(req.url).searchParams.get("k") || "";
  if (!K.test(k)) return json({ errore: "chiave non valida" }, 403);
  if (!process.env.ANTHROPIC_API_KEY) return json({ errore: "maestra non configurata" }, 503);

  // solo per le famiglie che esistono davvero (hanno già dei progressi salvati)
  const prog = getStore({ name: "progressi", consistency: "strong" });
  const { blobs } = await prog.list({ prefix: k + "/" });
  if (!blobs.length) return json({ errore: "famiglia sconosciuta" }, 403);

  let b; try { b = await req.json() } catch { return json({ errore: "richiesta non valida" }, 400) }
  const prompt = String(b.prompt || "");
  if (!prompt || prompt.length > MAX_PROMPT) return json({ errore: "domanda non valida" }, 400);

  // tetto giornaliero
  const lim = getStore({ name: "limiti", consistency: "strong" });
  const oggi = new Date().toISOString().slice(0, 10), chiave = `${k}/${oggi}`;
  const usati = Number(await lim.get(chiave)) || 0;
  if (usati >= MAX_AL_GIORNO) return json({ errore: "troppe correzioni oggi" }, 429);
  await lim.set(chiave, String(usati + 1));

  const client = new Anthropic({ timeout: 9000, maxRetries: 0 });
  try {
    const r = await client.beta.messages.create({
      model: "claude-opus-5-5",
      max_tokens: 4000,
      betas: ["server-side-fallback-2026-07-01"],
      fallbacks: "default",
      output_config: { effort: "low" },
      system: SYSTEM,
      messages: [{ role: "user", content: prompt }],
    });
    if (r.stop_reason === "refusal") return json({ errore: "la maestra non può rispondere" }, 422);
    const testo = r.content.filter((x) => x.type === "text").map((x) => x.text).join("");
    const risposta = primoJSON(testo);
    if (!risposta) return json({ errore: "risposta non leggibile" }, 502);
    return json({ risposta });
  } catch (e) {
    if (e instanceof Anthropic.AuthenticationError) return json({ errore: "chiave API non valida" }, 503);
    if (e instanceof Anthropic.RateLimitError) return json({ errore: "maestra occupata, riprova" }, 429);
    if (e instanceof Anthropic.APIError) return json({ errore: `errore della maestra (${e.status ?? "rete"})` }, 502);
    return json({ errore: "errore della maestra" }, 502);
  }
};

export const config = { path: "/api/claude" };
