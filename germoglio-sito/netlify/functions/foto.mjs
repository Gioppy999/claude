// Foto del quaderno: si salvano sul server della famiglia (Netlify Blobs) e si rileggono con la stessa chiave.
import { getStore } from "@netlify/blobs";
import { randomBytes } from "node:crypto";

const K = /^[A-Za-z0-9_-]{16,64}$/;
const ID = /^[A-Za-z0-9_-]{10,40}$/;
const TIPI = ["image/jpeg", "image/png", "image/webp"];
const MAX = 4 * 1024 * 1024;
const json = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { "content-type": "application/json", "cache-control": "no-store" } });

export default async (req) => {
  const url = new URL(req.url);
  const k = url.searchParams.get("k") || "";
  if (!K.test(k)) return json({ errore: "chiave non valida" }, 403);
  const store = getStore({ name: "foto", consistency: "strong" });

  if (req.method === "GET") {
    const id = url.searchParams.get("id") || "";
    if (!ID.test(id)) return json({ errore: "foto non valida" }, 400);
    const r = await store.getWithMetadata(`${k}/${id}`, { type: "arrayBuffer" });
    if (!r) return json({ errore: "foto non trovata" }, 404);
    return new Response(r.data, { headers: { "content-type": TIPI.includes(r.metadata?.tipo) ? r.metadata.tipo : "image/jpeg", "cache-control": "private, max-age=31536000, immutable" } });
  }
  if (req.method === "PUT") {
    const tipo = (req.headers.get("content-type") || "").split(";")[0].trim();
    if (!TIPI.includes(tipo)) return json({ errore: "Serve una foto (jpeg, png o webp)." }, 415);
    const dati = await req.arrayBuffer();
    if (!dati.byteLength) return json({ errore: "foto vuota" }, 400);
    if (dati.byteLength > MAX) return json({ errore: "La foto è troppo grande." }, 413);
    const id = randomBytes(12).toString("base64url");
    await store.set(`${k}/${id}`, dati, { metadata: { tipo, quando: new Date().toISOString() } });
    return json({ id });
  }
  return json({ errore: "metodo non ammesso" }, 405);
};

export const config = { path: "/api/foto" };
