// Função "musica": música personalizada com IA para caminhoneiro e família (página /musica).
// Mesma estrutura do Heartnote (quiz -> letra com Claude -> música no fal.ai -> prévia de 60 s -> pagamento -> música completa por e-mail),
// mas o pagamento é Pix/cartão no Mercado Pago, igual ao app.
//
// Rotas (todas em /functions/v1/musica/...):
//   POST quiz            -> grava o pedido e começa a gerar        {id}
//   GET  status?id=      -> andamento                              {status, progresso, etapa}
//   GET  ouvir?id=       -> prévia pronta: título, trecho da letra, link da prévia, preço
//   POST pagar           -> {id, forma:'pix'|'cartao', email?}     Pix (copia e cola + QR) ou link do cartão
//   POST conferir        -> {id, pagamento?}                       confere no Mercado Pago e entrega
//   POST mp              -> aviso do Mercado Pago (webhook)
//   POST falhook?id=&t=  -> aviso do fal.ai quando a música fica pronta
//
// Segredos (Supabase -> Edge Functions -> Secrets; nunca no código):
//   já existem: MP_ACCESS_TOKEN, SMTP_PASS
//   novos:      ANTHROPIC_API_KEY (letra), FAL_KEY (música)
// Opcionais: MUSICA_PRECO (oferta, padrão 14.90), MUSICA_PRECO_DEPOIS (padrão 24.90), MUSICA_PROMO_ATE (padrão 24/12 23:59 Brasília), MUSICA_PROMO_NOME, MUSICA_LIMITE_DIA (padrão 20 músicas automáticas por dia),
//            MUSICA_PROVEDOR (minimax|ace, padrão minimax), LYRICS_MODEL, MUSICA_AVISO (e-mail que recebe avisos)
// "Verify JWT" desligado (igual às outras funções).
import { createClient } from "jsr:@supabase/supabase-js@2";
import nodemailer from "npm:nodemailer@6.9.16";

const SB_URL = Deno.env.get("SUPABASE_URL")!;
const sb = createClient(SB_URL, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const SITE = "https://frete.trilhanova.shop/musica/";
const MARCA = "Canção da Estrada";
// Produto paralelo (página /presente, público geral). Mesmo servidor, mesma tabela; o pedido leva quiz.produto = "presente".
const SITE_PRES = "https://frete.trilhanova.shop/presente/";
const MARCA_PRES = "Canção Pra Quem Você Ama";
const ePres = (q: any) => q?.produto === "presente";
const siteDe = (q: any) => (ePres(q) ? SITE_PRES : SITE);
const marcaDe = (q: any) => (ePres(q) ? MARCA_PRES : MARCA);
const prodDe = (q: any) => (ePres(q) ? "presente" : "musica");
const DE = "nao-responda@trilhanova.shop";
const AVISO = () => Deno.env.get("MUSICA_AVISO") || "rafaeldisconzi@gmail.com";
// Oferta com data de fim de verdade: até MUSICA_PROMO_ATE vale MUSICA_PRECO; depois, MUSICA_PRECO_DEPOIS (o preço sobe sozinho).
// Quem fez o quiz durante a oferta mantém o preço da oferta (o valor fica gravado no pedido).
const PROMO_ATE = () => Date.parse(Deno.env.get("MUSICA_PROMO_ATE") || "2026-12-25T02:59:59Z"); // 24/12 23:59 Brasília
const PROMO_NOME = () => Deno.env.get("MUSICA_PROMO_NOME") || "Oferta de Natal";
const emPromo = () => Date.now() < PROMO_ATE();
const PRECO_PROMO = () => Math.max(5, Number(Deno.env.get("MUSICA_PRECO") || "14.90") || 14.9);
const PRECO_DEPOIS = () => Math.max(5, Number(Deno.env.get("MUSICA_PRECO_DEPOIS") || "24.90") || 24.9);
const PRECO = () => (emPromo() ? PRECO_PROMO() : PRECO_DEPOIS());
const LIMITE_DIA = () => Number(Deno.env.get("MUSICA_LIMITE_DIA") || "20") || 20;

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "content-type, authorization, apikey, x-client-info",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
};
const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...CORS, "Content-Type": "application/json" } });
const ID_RE = /^[0-9a-f-]{36}$/;
const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
// @ts-ignore EdgeRuntime existe no Supabase
const bg = (p: Promise<unknown>) => EdgeRuntime.waitUntil(p.catch((e) => console.error("bg", e)));
const limpa = (s: unknown, n = 1500) => String(s ?? "").slice(0, n).replace(/[<>]/g, "").trim();
const errMsg = (e: unknown) => String((e as Error)?.message || e).slice(0, 400);
const brl = (v: number) => "R$ " + v.toFixed(2).replace(".", ",");
const MUITO = "Muitos pedidos saindo desta internet agora. Espere uns minutos e tente de novo, ou use os dados móveis.";

// ---------- e-mail ----------
async function mandar(to: string, assunto: string, texto: string, marca = MARCA) {
  const pass = Deno.env.get("SMTP_PASS");
  if (!pass) throw new Error("SMTP_PASS não configurado");
  const t = nodemailer.createTransport({ host: "smtp.hostinger.com", port: 465, secure: true, auth: { user: DE, pass } });
  await t.sendMail({ from: `${marca} <${DE}>`, to, subject: assunto, text: texto });
}
const avisar = (assunto: string, texto: string) => mandar(AVISO(), `[Música] ${assunto}`, texto).catch((e) => console.error("aviso", e));

// Limite por IP (mesma função do banco que a 'pix' usa). Se o banco falhar, deixa passar.
async function liberado(req: Request, acao: string, max: number, janelaMin: number) {
  const ip = (req.headers.get("cf-connecting-ip") || req.headers.get("x-forwarded-for") || "desconhecido").split(",")[0].trim().slice(0, 64);
  const { data, error } = await sb.rpc("limitar_cobranca", { ip_: ip, acao_: acao, max_: max, janela_min: janelaMin });
  if (error) { console.error(error); return true; }
  return data === true;
}

async function salvar(id: string, patch: Record<string, unknown>) {
  const { error } = await sb.from("musicas").update(patch).eq("id", id);
  if (error) console.error("salvar", id, error.message);
}
async function addMeta(id: string, extra: Record<string, unknown>) {
  const { data } = await sb.from("musicas").select("meta").eq("id", id).maybeSingle();
  await salvar(id, { meta: { ...(data?.meta || {}), ...extra } });
}

const ETAPAS = ["Lendo a sua história…", "Escrevendo a letra…", "Compondo a melodia…", "Gravando a voz…", "Últimos retoques…"];
const NA_FILA = "Sua música está no estúdio. Mandamos o link da prévia no seu e-mail assim que ficar pronta.";
const PRONTA = "Sua prévia está pronta!";
const tituloPadrao = (n: string) => `Uma música para ${n}`;

// ---------- quiz: opções aceitas (o navegador manda a chave; aqui vira texto para a IA) ----------
const PARA: Record<string, string> = {
  esposa: "his wife (written from the truck driver to his wife, missing her while on the road)",
  filhos: "his children (written from the truck driver father to his kids, missing them while on the road)",
  mae: "his mother (written from the truck driver to his mom)",
  pai_caminhoneiro: "a father who is a truck driver (written by his children to him)",
  marido_caminhoneiro: "a husband who is a truck driver (written by his wife to him)",
  amigo: "a truck driver friend (written by a friend)",
  eu: "the truck driver himself (a song about his own life and story on the road, sung in first person)",
  outro: "someone special in a truck driver's life",
};
const PARA_GERAL: Record<string, string> = {
  namorada: "my girlfriend (a love song from me to her)",
  namorado: "my boyfriend (a love song from me to him)",
  esposa: "my wife (a love song from her husband)",
  marido: "my husband (a love song from his wife)",
  mae: "my mother (a thank-you song from her child)",
  pai: "my father (a thank-you song from his child)",
  filho: "my child (a song from a parent to their son or daughter)",
  avos: "my grandparents (a tribute from a grandchild)",
  amigo: "a close friend (a song about our friendship)",
  casal: "a couple, for their wedding or anniversary",
  eu: "myself (a song about my own story, sung in first person)",
  outro: "someone special in my life",
};
const OCASIAO: Record<string, string> = {
  casamento: "a wedding",
  namoro: "a romantic declaration of love",
  nascimento: "the birth of a baby",
  dia_das_maes: "Mother's Day",
  formatura: "a graduation",
  saudade: "missing home and family while on the road",
  aniversario: "birthday",
  natal: "Christmas and New Year",
  dia_dos_pais: "Father's Day",
  volta: "coming back home after a long trip",
  homenagem: "a tribute / thank you for all the effort and sacrifice",
  so_porque: "just because, to say I love you",
};
const ESTILO: Record<string, string> = {
  modao: "brazilian sertanejo raiz, moda de viola, viola caipira, acoustic guitar, accordion, nostalgic",
  sertanejo: "brazilian romantic sertanejo, acoustic guitar, viola, emotional, modern production",
  gospel: "brazilian gospel, piano, uplifting, choir backing",
  forro: "brazilian forro, accordion, zabumba, triangle, danceable",
  pagode: "brazilian pagode, cavaquinho, pandeiro, samba groove",
  rock: "brazilian road rock, electric guitar, drums, driving rhythm, anthem",
  pop: "brazilian pop, warm modern production, catchy chorus, acoustic guitar and soft drums",
  mpb: "brazilian MPB, acoustic guitar, gentle percussion, poetic, intimate",
  romantico: "brazilian romantic ballad, piano and strings, emotional, slow tempo",
  samba: "brazilian samba, cavaquinho, pandeiro, surdo, warm and joyful, classic samba groove",
  bossa: "bossa nova, nylon guitar, soft brushed drums, intimate, smooth and romantic",
  piseiro: "brazilian piseiro, accordion, keyboard, bass, danceable northeastern groove",
  funk: "brazilian melody funk, catchy beat, bass, modern and romantic",
  reggae: "reggae, relaxed offbeat guitar, warm bass, sunny and affectionate",
  poprock: "brazilian pop rock, electric guitar, drums, energetic, anthem chorus",
  rap: "brazilian rap, rhythmic spoken verses with a sung chorus, boom bap beat, heartfelt",
  violao: "solo voice and acoustic guitar, simple and intimate, campfire feel",
};
const CLIMA: Record<string, string> = {
  emocionante: "emotional, heartfelt, tender",
  saudade: "nostalgic, longing, warm",
  alegre: "joyful, upbeat, bright",
};

// ---------- letra (Claude) ----------
// Palavras que a IA de música já pronunciou errado (Rafael ouviu em 08/12/2026). A letra não pode ter nenhuma delas.
const PROIBIDAS = ["boleia", "boleias", "churrasco", "churrascos", "churrasquinho"];
// O que pode sair errado no canto: algarismos, siglas/letras soltas, palavras proibidas.
// Palavra da lista só pode aparecer se o próprio cliente escreveu ela na história (pedido do Rafael, 08/12/2026).
export function proibidasPara(historia: string): string[] {
  const h = String(historia || "").toLowerCase();
  return PROIBIDAS.filter((w) => !new RegExp("\\b" + w + "\\b").test(h));
}
export function riscosDaLetra(letra: string, proibidas: string[] = PROIBIDAS): string[] {
  const r: string[] = [];
  const texto = letra.split("\n").filter((l) => !/^\s*\[[^\]]*\]\s*$/.test(l)).join("\n");
  if (/\d/.test(texto)) r.push("números");
  const siglas = texto.match(/\b[A-Z]{2,5}\b/g);
  if (siglas) r.push("siglas " + [...new Set(siglas)].join(" "));
  for (const w of proibidas) if (new RegExp("\\b" + w + "\\b", "i").test(texto)) r.push(w);
  return r;
}
async function escreverLetra(q: any): Promise<{ titulo: string; letra: string }> {
  let ultimo: { titulo: string; letra: string } | null = null, riscos: string[] = [];
  for (let tentativa = 0; tentativa < 3; tentativa++) {
    ultimo = await escreverLetraUmaVez(q, riscos);
    riscos = riscosDaLetra(ultimo.letra, proibidasPara(q.historia));
    if (!riscos.length) return ultimo;
    console.log("letra com riscos, refazendo:", riscos.join(", "));
  }
  return ultimo!; // ainda com risco: a versão cantada passa pelo paraCantar
}
async function escreverLetraUmaVez(q: any, riscosAntes: string[]): Promise<{ titulo: string; letra: string }> {
  const key = Deno.env.get("ANTHROPIC_API_KEY");
  if (!key) throw new Error("ANTHROPIC_API_KEY não configurado");
  const prompt = `Write original song lyrics in Brazilian Portuguese (natural, colloquial Brazilian, the way people talk in the interior of Brazil; not European Portuguese).
${ePres(q) ? "This is a personalized gift song for anyone (not about truck drivers). Do not mention trucks or roads unless the customer's own details do. Use warm everyday imagery that fits the story, without clichés piled up and without inventing facts." : "This is for a Brazilian truck driver (caminhoneiro) and his family. Use road life imagery only where it fits naturally (estrada, caminhão, cabine, volante, rodovia, posto, saudade de casa, voltar pra casa, a família esperando), without clichés piled up and without inventing facts."}
First line "TITLE: ...", then the lyrics with section tags in square brackets on their own line, in this order: [Verse], [Chorus], [Verse], [Chorus], [Bridge], [Chorus].
Keep the whole text, including tags, between 900 and 1500 characters, with short singable lines that rhyme naturally.
The song is for: ${ePres(q) ? (PARA_GERAL[q.para] || PARA_GERAL.outro) : (PARA[q.para] || PARA.outro)}. Name to use: ${q.nome}. Occasion: ${OCASIAO[q.ocasiao] || q.ocasiao}. Style: ${ESTILO[q.estilo] || q.estilo}. Mood: ${CLIMA[q.clima] || q.clima}. Sung by a ${q.voz === "feminina" ? "female" : "male"} voice.
Use these real details naturally and do not invent other facts (keep names, places and truck models as written): """${q.historia}"""
SINGABILITY (very important: the singing AI mispronounces numbers and codes, and the customer reads these lyrics):
- Do NOT use numbers or quantities at all (no ages, years, hours, kilometers, model numbers, highway numbers, "35 anos", "nove da noite", "BR 116"). Say it another way: "tantos anos de estrada", "toda noite", "a rodovia", "o meu Scania".
- No abbreviations, acronyms or single letters. Truck brands are fine written normally (Scania, Volvo, Mercedes), but never with a model number.
- No English or foreign words, no emojis, no symbols (&, %, /, +).
- Prefer common, everyday words that are easy to sing; avoid rare words and tongue twisters. Keep correct accents (você, coração, saudade).
${proibidasPara(q.historia).length ? `- NEVER use these words, the singing AI mispronounces them: ${proibidasPara(q.historia).join(", ")}. Use other words (cabine, volante, almoço de domingo, a festa em casa).` : ""}
Plain text only, no commentary.${riscosAntes.length ? `\nYOUR PREVIOUS DRAFT WAS REJECTED because it had: ${riscosAntes.join(", ")}. Rewrite it without any of that.` : ""}`;
  const r = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    signal: AbortSignal.timeout(60000),
    headers: { "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({ model: Deno.env.get("LYRICS_MODEL") || "claude-sonnet-5-5", max_tokens: 6000, messages: [{ role: "user", content: prompt }] }),
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error("letra " + r.status + ": " + JSON.stringify(j).slice(0, 200));
  // a resposta pode trazer um bloco "thinking" antes: fica só o texto
  const t: string = (j.content || []).filter((c: any) => c.type === "text").map((c: any) => c.text).join("\n");
  const m = t.match(/^TITLE:\s*(.+)$/m);
  const letra = t.replace(/^TITLE:.*\n?/m, "").trim();
  if (letra.length < 200) throw new Error("letra curta demais");
  return { titulo: (m ? m[1].trim().replace(/^["“]|["”]$/g, "") : tituloPadrao(q.nome)).slice(0, 120), letra };
}

// ---------- música (fila do fal.ai + aviso) ----------
const PREVIA_SEG = 60;
type Provedor = "minimax" | "ace";
const ENDPOINT: Record<Provedor, string> = { minimax: "fal-ai/minimax-music/v2", ace: "fal-ai/ace-step-1.5" };
const provedorDe = (u: string): Provedor => (String(u).includes("ace-step") ? "ace" : "minimax");
function estilo(q: any) {
  return [ESTILO[q.estilo] || q.estilo, CLIMA[q.clima] || q.clima, q.voz === "feminina" ? "female lead vocal" : "male lead vocal", "sung in Brazilian Portuguese", "native Brazilian singer, Brazilian accent, clear diction, every word intelligible"].filter(Boolean).join(", ");
}

// ---------- texto para cantar: números e siglas viram palavras (a IA de música lê ao pé da letra) ----------
const UN = ["zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez", "onze", "doze", "treze", "quatorze", "quinze", "dezesseis", "dezessete", "dezoito", "dezenove"];
const DEZ = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"];
const CEM = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos", "setecentos", "oitocentos", "novecentos"];
function ate999(n: number): string {
  if (n < 20) return UN[n];
  if (n < 100) return DEZ[Math.floor(n / 10)] + (n % 10 ? " e " + UN[n % 10] : "");
  if (n === 100) return "cem";
  return CEM[Math.floor(n / 100)] + (n % 100 ? " e " + ate999(n % 100) : "");
}
export function porExtenso(n: number): string {
  if (!Number.isFinite(n) || n < 0 || n > 999999) return String(n);
  if (n < 1000) return ate999(n);
  const mil = Math.floor(n / 1000), r = n % 1000;
  const m = mil === 1 ? "mil" : ate999(mil) + " mil";
  if (!r) return m;
  return m + (r < 100 || r % 100 === 0 ? " e " : " ") + ate999(r);
}
const LETRA_PT: Record<string, string> = { A: "á", B: "bê", C: "cê", D: "dê", E: "é", F: "éfe", G: "gê", H: "agá", I: "i", J: "jota", K: "cá", L: "éle", M: "ême", N: "ene", O: "ó", P: "pê", Q: "quê", R: "érre", S: "ésse", T: "tê", U: "u", V: "vê", W: "dáblio", X: "xis", Y: "ípsilon", Z: "zê" };
const SIGLA_PALAVRA: Record<string, string> = { BR: "bê-érre", GPS: "gê-pê-ésse", CB: "cê-bê", DAF: "dáfe", VW: "vê-dáblio" };
// Palavras que a IA de música pronuncia errado: como escrever para soar certo (só na versão cantada; o cliente vê a letra normal).
// Para corrigir uma palavra nova: acrescente aqui (minúsculas) e publique a função de novo.
const PRONUNCIA: Record<string, string> = {
  boleia: "boléia", boleias: "boléias", ideia: "idéia", ideias: "idéias", geleia: "geléia", plateia: "platéia", estreia: "estréia",
  scania: "Scânia", volvo: "Vólvo", mercedes: "Mercêdes",
  churrasco: "churrásco", churrascos: "churráscos", churrasquinho: "churrasquínho",
};
function pronuncia(linha: string): string {
  return linha.replace(/[A-Za-zÀ-ÿ]+/g, (w) => {
    const t = PRONUNCIA[w.toLowerCase()];
    if (!t) return w;
    return w[0] === w[0].toUpperCase() ? t[0].toUpperCase() + t.slice(1) : t;
  });
}
export function paraCantar(letra: string): string {
  return letra.split("\n").map((linha) => {
    if (/^\s*\[[^\]]*\]\s*$/.test(linha)) return linha; // [Verse], [Chorus]…
    return linha
      .replace(/(\d+)[.](\d{3})(?!\d)/g, "$1$2") // 1.500 -> 1500
      .replace(/\d+/g, (d) => porExtenso(Number(d)))
      .replace(/\bkm\b/gi, "quilômetros")
      .replace(/%/g, " por cento").replace(/&/g, " e ").replace(/\s\+\s/g, " mais ")
      .replace(/\b[A-Z]{1,4}\b/g, (w) => SIGLA_PALAVRA[w] || (w.length === 1 && (w === "E" || w === "O" || w === "A" || w === "À") ? w : w.split("").map((c) => LETRA_PT[c] || c).join("-")))
      .replace(/\s{2,}/g, " ")
      .replace(/^.*$/, (l) => pronuncia(l));
  }).join("\n");
}
async function senhaAviso(id: string) {
  const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(Deno.env.get("FAL_KEY") || "x"), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const s = new Uint8Array(await crypto.subtle.sign("HMAC", k, new TextEncoder().encode(id)));
  return Array.from(s.slice(0, 16)).map((b) => b.toString(16).padStart(2, "0")).join("");
}
async function falEnviar(id: string, q: any, letra: string, p: Provedor) {
  const key = Deno.env.get("FAL_KEY");
  if (!key) throw new Error("FAL_KEY não configurado");
  let body: Record<string, unknown>;
  if (p === "minimax") {
    // MiniMax entende [Intro] [Verse] [Chorus] [Bridge] [Outro]
    const ly = paraCantar(letra).replace(/\[(?:pre-?chorus)[^\]]*\]/gi, "[Verse]").replace(/\[(?:final |last )?chorus[^\]]*\]/gi, "[Chorus]").replace(/\[verse[^\]]*\]/gi, "[Verse]").replace(/\[bridge[^\]]*\]/gi, "[Bridge]").slice(0, 2900);
    body = { prompt: estilo(q).slice(0, 300), lyrics_prompt: ly };
  } else {
    body = { prompt: estilo(q).slice(0, 500), lyrics: paraCantar(letra).slice(0, 4000), duration: 150, thinking: false, vocal_language: "pt", num_outputs: 1 };
  }
  const hook = `${SB_URL}/functions/v1/musica/falhook?id=${id}&t=${await senhaAviso(id)}`;
  const r = await fetch(`https://queue.fal.run/${ENDPOINT[p]}?fal_webhook=${encodeURIComponent(hook)}`, {
    method: "POST", signal: AbortSignal.timeout(30000),
    headers: { Authorization: "Key " + key, "content-type": "application/json" }, body: JSON.stringify(body),
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok || !j.status_url) throw new Error(`fal ${p} ${r.status}: ` + JSON.stringify(j).slice(0, 250));
  return { status_url: String(j.status_url), response_url: String(j.response_url) };
}

// Corta só os primeiros 60 s, para a música completa nunca chegar ao navegador antes do pagamento. (igual ao Heartnote)
function id3Size(b: Uint8Array) {
  return b[0] === 0x49 && b[1] === 0x44 && b[2] === 0x33 ? 10 + (((b[6] & 127) << 21) | ((b[7] & 127) << 14) | ((b[8] & 127) << 7) | (b[9] & 127)) + ((b[5] & 16) ? 10 : 0) : 0;
}
function cortaMp3(buf: Uint8Array, secs: number): Uint8Array {
  let o = id3Size(buf);
  while (o + 4 < buf.length && !(buf[o] === 0xff && (buf[o + 1] & 0xe0) === 0xe0)) o++;
  if (o + 4 >= buf.length) return buf.slice(0, Math.floor(buf.length * 0.4));
  const ver = (buf[o + 1] >> 3) & 3, bi = (buf[o + 2] >> 4) & 15, si = (buf[o + 2] >> 2) & 3, mono = ((buf[o + 3] >> 6) & 3) === 3;
  const BR1 = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320], BR2 = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160];
  const SR: Record<number, number[]> = { 3: [44100, 48000, 32000], 2: [22050, 24000, 16000], 0: [11025, 12000, 8000] };
  const kbps = (ver === 3 ? BR1 : BR2)[bi] || 128, sr = (SR[ver] || SR[3])[si] || 44100, spf = ver === 3 ? 1152 : 576;
  const out = buf.slice(0);
  const side = ver === 3 ? (mono ? 17 : 32) : (mono ? 9 : 17), x = o + 4 + side;
  const tag = String.fromCharCode(out[x], out[x + 1], out[x + 2], out[x + 3]);
  let total = 0;
  if ((tag === "Xing" || tag === "Info") && (out[x + 7] & 1)) total = ((out[x + 8] << 24) | (out[x + 9] << 16) | (out[x + 10] << 8) | out[x + 11]) >>> 0;
  if (tag === "Xing" || tag === "Info") for (let i = 0; i < 4; i++) out[x + i] = 0;
  let end: number;
  if (total > 0) { const dur = (total * spf) / sr; end = dur <= secs ? buf.length : o + Math.floor((buf.length - o) * (secs / dur)); }
  else end = o + Math.floor((secs * kbps * 1000) / 8);
  return out.slice(0, Math.min(buf.length, end));
}
function cortaPrevia(buf: Uint8Array, ext: string, secs: number): Uint8Array {
  if (ext === "mp3") return cortaMp3(buf, PREVIA_SEG);
  const ratio = Math.min(1, PREVIA_SEG / Math.max(secs || 150, PREVIA_SEG));
  if (ratio >= 1) return buf;
  if (ext === "wav") {
    const dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
    let p = 12;
    while (p + 8 <= buf.length) {
      const tag = String.fromCharCode(buf[p], buf[p + 1], buf[p + 2], buf[p + 3]), sz = dv.getUint32(p + 4, true);
      if (tag === "data") {
        const keep = Math.floor((sz * ratio) / 4) * 4, out = new Uint8Array(p + 8 + keep);
        out.set(buf.subarray(0, p + 8 + keep));
        const o = new DataView(out.buffer); o.setUint32(4, out.length - 8, true); o.setUint32(p + 4, keep, true);
        return out;
      }
      p += 8 + sz + (sz % 2);
    }
    return buf;
  }
  const out = buf.slice(0, Math.floor(buf.length * ratio));
  const o = id3Size(out);
  if (ext === "flac" && out[o] === 0x66 && out[o + 1] === 0x4c && out[o + 2] === 0x61 && out[o + 3] === 0x43) {
    out[o + 22] = out[o + 22] & 0xf0; out[o + 23] = 0; out[o + 24] = 0; out[o + 25] = 0;
    for (let i = o + 26; i < o + 42; i++) out[i] = 0;
  }
  return out;
}

// ---------- "ouvido": a IA escuta a prévia e confere a pronúncia (Whisper na Groq, plano grátis, mesma chave do app) ----------
const semAcento = (t: string) => t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
const palavrasDe = (t: string) => (semAcento(t).match(/[a-z]+/g) || []);
// Compara a letra com o que a IA ouviu: alinha as duas listas (maior sequência em comum) e vê quais palavras da parte cantada não apareceram.
export function compararLetra(letra: string, ouvido: string) {
  const ouv = palavrasDe(ouvido);
  // a prévia tem só o começo da música: compara só o trecho da letra do tamanho do que foi ouvido (+10%)
  const esp = palavrasDe(letra.split("\n").filter((l) => !/^\s*\[[^\]]*\]\s*$/.test(l)).join(" ")).slice(0, Math.round(ouv.length * 1.1) + 2);
  const n = esp.length, m = ouv.length;
  const dp: number[][] = Array.from({ length: n + 1 }, () => new Array(m + 1).fill(0));
  const igual = (a: string, b: string) => a === b || (a.length >= 5 && b.length >= 5 && a.slice(0, a.length - 1) === b.slice(0, b.length - 1));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) dp[i][j] = igual(esp[i], ouv[j]) ? 1 + dp[i + 1][j + 1] : Math.max(dp[i + 1][j], dp[i][j + 1]);
  const achou = new Array(n).fill(false);
  let i = 0, j = 0, ultimo = -1;
  while (i < n && j < m) {
    if (igual(esp[i], ouv[j])) { achou[i] = true; ultimo = i; i++; j++; }
    else if (dp[i + 1][j] >= dp[i][j + 1]) i++; else j++;
  }
  const parte = esp.slice(0, Math.max(ultimo + 1, Math.min(esp.length, ouv.length)));
  const faltando: string[] = [];
  parte.forEach((w, k) => { if (!achou[k] && w.length >= 3 && !faltando.includes(w)) faltando.push(w); });
  const conta = parte.filter((w) => w.length >= 3).length || 1;
  const nota = Math.round((1 - faltando.length / conta) * 100);
  return { nota, faltando, palavras_cantadas: parte.length };
}
async function ouvirComIA(id: string, forcar = false) {
  const { data: row } = await sb.from("musicas").select("letra,previa_url,meta,status").eq("id", id).maybeSingle();
  if (!row || row.status !== "pronta" || !row.previa_url) return null;
  if (row.meta?.ouvido && !forcar) return row.meta.ouvido;
  const key = Deno.env.get("GROQ_API_KEY");
  if (!key) throw new Error("GROQ_API_KEY não configurado");
  const audio = new Uint8Array(await (await fetch(row.previa_url, { signal: AbortSignal.timeout(30000) })).arrayBuffer());
  const fd = new FormData();
  fd.append("file", new Blob([audio], { type: "audio/mpeg" }), "previa.mp3");
  fd.append("model", "whisper-large-v3");
  fd.append("language", "pt");
  fd.append("temperature", "0");
  fd.append("response_format", "json"); // sem a letra como dica: senão ela "adivinha" as palavras certas
  const r = await fetch("https://api.groq.com/openai/v1/audio/transcriptions", { method: "POST", headers: { Authorization: `Bearer ${key}` }, body: fd, signal: AbortSignal.timeout(60000) });
  if (!r.ok) throw new Error(`whisper ${r.status}: ${(await r.text()).slice(0, 200)}`);
  const texto = String((await r.json()).text || "").trim();
  const ouvido = { texto, ...compararLetra(row.letra || "", texto), em: new Date().toISOString() };
  await addMeta(id, { ouvido });
  return ouvido;
}

async function praFila(id: string, q: any, motivo: string) {
  await salvar(id, { status: "fila", progresso: 45, etapa: NA_FILA, erro: motivo.slice(0, 400) });
  await avisar(`não gerou sozinha (${q.nome})`, `Pedido ${id} foi para a fila. O cliente viu "mandamos por e-mail quando ficar pronta".\nMotivo: ${motivo}\n\nPeça ao Claude para refazer este pedido.`);
}

// Confere uma música gerando no fal e termina se estiver pronta. Pode ser chamada várias vezes (aviso, tela, varredura).
async function falConferir(id: string): Promise<string> {
  const key = Deno.env.get("FAL_KEY") || "";
  const { data: row } = await sb.from("musicas").select("status,fal_status_url,fal_result_url,quiz,titulo,letra,meta").eq("id", id).maybeSingle();
  if (!row) return "desconhecida";
  const q: any = row.quiz || {}, meta: any = row.meta || {};
  if (row.status === "finalizando") {
    if (Date.now() - (meta.fin_em || 0) > 180000) await sb.from("musicas").update({ status: "gerando" }).eq("id", id).eq("status", "finalizando");
    return "gerando";
  }
  if (row.status !== "gerando" || !row.fal_status_url) return row.status;
  const p = provedorDe(row.fal_status_url);
  try {
    const st = await fetch(row.fal_status_url, { headers: { Authorization: "Key " + key }, signal: AbortSignal.timeout(15000) }).then((r) => r.json());
    if (st.status !== "COMPLETED") {
      if (/FAIL|ERROR/i.test(String(st.status || ""))) throw new Error("fal status " + JSON.stringify(st).slice(0, 200));
      if (Date.now() - (meta.enviada_em || 0) > 20 * 60000) throw new Error("fal demorou mais de 20 min");
      return "gerando";
    }
    const pega = await sb.from("musicas").update({ status: "finalizando", meta: { ...meta, fin_em: Date.now() } }).eq("id", id).eq("status", "gerando").select("id");
    if (!pega.data || !pega.data.length) return "gerando";
    const rr = await fetch(row.fal_result_url, { headers: { Authorization: "Key " + key }, signal: AbortSignal.timeout(20000) }).catch(() => null);
    const res: any = rr ? await rr.json().catch(() => ({})) : {};
    const au = res.audio || (res.audios && res.audios[0] && (res.audios[0].audio || res.audios[0])) || {};
    if (rr && rr.status >= 400 && rr.status < 500) {
      await salvar(id, { status: "gerando" });
      throw new Error("fal resultado " + rr.status + ": " + JSON.stringify(res).slice(0, 250));
    }
    try {
      if (!au.url) throw new Error("ainda sem link do áudio");
      const ct = String(au.content_type || ""), u = String(au.url);
      const ext = /flac/.test(ct) || /\.flac(\?|$)/.test(u) ? "flac" : /wav/.test(ct) || /\.wav(\?|$)/.test(u) ? "wav" : "mp3";
      const mime = ext === "flac" ? "audio/flac" : ext === "wav" ? "audio/wav" : "audio/mpeg";
      const buf = new Uint8Array(await (await fetch(u, { signal: AbortSignal.timeout(60000) })).arrayBuffer());
      if (buf.length < 50000) throw new Error("áudio pequeno demais: " + buf.length);
      const prev = cortaPrevia(buf, ext, Number(res.duration) || 150);
      const caminhoCompleta = `completa/${id}-${crypto.randomUUID()}.${ext}`, caminhoPrevia = `previa/${id}.${ext}`;
      const u1 = await sb.storage.from("musicas").upload(caminhoCompleta, buf, { contentType: mime, upsert: true });
      if (u1.error) throw new Error("upload completa: " + u1.error.message);
      const u2 = await sb.storage.from("musicas").upload(caminhoPrevia, prev, { contentType: mime, upsert: true });
      if (u2.error) throw new Error("upload prévia: " + u2.error.message);
      const pub = (x: string) => sb.storage.from("musicas").getPublicUrl(x).data.publicUrl;
      await salvar(id, { status: "pronta", progresso: 100, etapa: PRONTA, erro: null, previa_url: pub(caminhoPrevia) + "?v=" + Date.now(), completa_url: pub(caminhoCompleta), meta: { ...meta, fin_em: undefined, pronta_em: Date.now(), provedor: p, bytes: buf.length } });
      try {
        await mandar(q.email, `Sua música para ${q.nome} está pronta para ouvir`,
          `Olá!\n\nA prévia grátis da música que fizemos para ${q.nome} está pronta. Ouça aqui:\n${siteDe(q)}?id=${id}\n\nSe gostar, você libera a música completa nessa mesma página, com Pix ou cartão.\n\n${marcaDe(q)}`, marcaDe(q));
      } catch (e) { console.error("e-mail prévia", id, e); }
      bg(ouvirComIA(id).catch((e) => console.error("ouvido", id, e)));
      return "pronta";
    } catch (e) {
      const tentativas = (meta.fin_tentativas || 0) + 1;
      await salvar(id, { status: "gerando", erro: "finalizar: " + errMsg(e), meta: { ...meta, fin_em: undefined, fin_tentativas: tentativas } });
      if (tentativas < 3) return "gerando";
      throw e;
    }
  } catch (e) {
    const motivo = errMsg(e);
    // falhou no MiniMax: tenta o outro modelo uma vez, depois vai para a fila (Rafael resolve)
    if (p === "minimax" && !motivo.startsWith("upload")) {
      try {
        const f = await falEnviar(id, q, row.letra || "", "ace");
        await salvar(id, { status: "gerando", erro: "minimax falhou, usando ace: " + motivo, fal_status_url: f.status_url, fal_result_url: f.response_url, meta: { quiz_em: meta.quiz_em, enviada_em: Date.now(), provedor: "ace", reserva: motivo } });
        return "gerando";
      } catch (e2) { await praFila(id, q, motivo + " | ace: " + errMsg(e2)); return "fila"; }
    }
    await praFila(id, q, motivo);
    return "fila";
  }
}

// Gasto controlado: no máximo MUSICA_LIMITE_DIA músicas automáticas por dia e 3 por e-mail por dia.
async function podeGerar(q: any): Promise<string> {
  if (!Deno.env.get("FAL_KEY")) return "sem FAL_KEY";
  const dia = new Date(Date.now() - 86400000).toISOString();
  const a = await sb.from("musicas").select("id", { count: "exact", head: true }).filter("quiz->>email", "eq", q.email).gte("criado_em", dia);
  if ((a.count || 0) > 3) return "mesmo e-mail pediu mais de 3 em 24 h";
  const b = await sb.from("musicas").select("id", { count: "exact", head: true }).in("status", ["gerando", "finalizando", "pronta"]).gte("criado_em", dia);
  if ((b.count || 0) >= LIMITE_DIA()) return `limite de ${LIMITE_DIA()} músicas automáticas em 24 h`;
  return "";
}

async function gerar(id: string, q: any) {
  const t0 = Date.now();
  let titulo = tituloPadrao(q.nome), letra = "";
  try {
    await salvar(id, { status: "escrevendo", progresso: 8, etapa: ETAPAS[1], meta: { quiz_em: t0 } });
    ({ titulo, letra } = await escreverLetra(q));
  } catch (e) {
    await salvar(id, { titulo });
    await praFila(id, q, "letra: " + errMsg(e));
    return;
  }
  const bloqueio = await podeGerar(q);
  if (bloqueio) { await salvar(id, { titulo, letra }); await praFila(id, q, bloqueio); return; }
  const primeiro: Provedor = (q.provedor || Deno.env.get("MUSICA_PROVEDOR")) === "ace" ? "ace" : "minimax";
  const ordem: Provedor[] = primeiro === "minimax" ? ["minimax", "ace"] : ["ace", "minimax"];
  for (const p of ordem) {
    try {
      const f = await falEnviar(id, q, letra, p);
      await salvar(id, { titulo, letra, status: "gerando", progresso: 35, etapa: ETAPAS[2], erro: null, fal_status_url: f.status_url, fal_result_url: f.response_url, meta: { quiz_em: t0, letra_ms: Date.now() - t0, enviada_em: Date.now(), provedor: p } });
      return;
    } catch (e) {
      console.error("enviar", p, e);
      if (p !== primeiro) { await salvar(id, { titulo, letra }); await praFila(id, q, errMsg(e)); }
    }
  }
}

// ---------- Mercado Pago ----------
// ---- Painel de tracking (Cloudflare). Só avisa se PAINEL_URL e PAINEL_KEY existirem nos Secrets. Nunca trava o pagamento.
const PAINEL_URL = Deno.env.get("PAINEL_URL"), PAINEL_KEY = Deno.env.get("PAINEL_KEY");
const TRK_CAMPOS = ["vid", "fbc", "fbp", "fbclid", "utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"];
function trkMeta(o: any) { const m: Record<string, string> = {}; for (const k of TRK_CAMPOS) if (o && o[k]) m[k] = String(o[k]).slice(0, 300); return m; }
async function painel(p: any, produto: string) {
  if (!PAINEL_URL || !PAINEL_KEY || !p || !p.id) return;
  try {
    await fetch(`${PAINEL_URL}/api/mp`, {
      method: "POST", headers: { "content-type": "application/json", "x-webhook-key": PAINEL_KEY },
      body: JSON.stringify({
        p: { id: p.id, status: p.status, transaction_amount: p.transaction_amount, payment_type_id: p.payment_type_id, payment_method_id: p.payment_method_id,
          transaction_details: { net_received_amount: p.transaction_details?.net_received_amount }, payer: { email: p.payer?.email } },
        extra: { product: produto, ...(p.metadata || {}) },
      }),
    });
  } catch (_) { /* o painel é extra: erro aqui não pode atrapalhar a venda */ }
}

async function mp(path: string, init: RequestInit = {}) {
  const token = Deno.env.get("MP_ACCESS_TOKEN");
  if (!token) throw new Error("MP_ACCESS_TOKEN não configurado");
  const r = await fetch("https://api.mercadopago.com" + path, {
    ...init,
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json", ...(init.headers || {}) },
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(`Mercado Pago ${r.status}: ${JSON.stringify(j).slice(0, 400)}`);
  return j;
}

// Busca o pagamento no Mercado Pago (fonte da verdade). Se aprovado, marca como paga e manda a música completa (uma vez só).
async function conferirPagamento(pagamentoId: string): Promise<{ status: string; id?: string }> {
  if (!/^\d+$/.test(pagamentoId)) return { status: "invalido" };
  const p = await mp(`/v1/payments/${pagamentoId}`);
  const [tipo, id] = String(p.external_reference || "").split("|");
  if (tipo !== "musica" || !ID_RE.test(id || "")) return { status: "outro" };
  bg(painel(p, p.metadata?.produto === "presente" ? "presente" : "musica"));
  if (p.status !== "approved") return { status: String(p.status), id };
  const { data: row } = await sb.from("musicas").select("quiz,titulo,letra,completa_url,pago_em,valor").eq("id", id).maybeSingle();
  if (!row) return { status: "desconhecida", id };
  const valor = Number(p.transaction_amount) || 0;
  if (valor + 0.001 < Number(row.valor || PRECO())) { await avisar("valor pago menor que o preço", `Pedido ${id}, pagamento ${pagamentoId}: pago ${brl(valor)}. Nada foi entregue.`); return { status: "valor", id }; }
  // trava: só quem marcar primeiro entrega (aviso do MP e tela podem chegar juntos)
  const marca = await sb.from("musicas").update({ pago_em: new Date().toISOString(), mp_id: pagamentoId }).eq("id", id).is("pago_em", null).select("id");
  if (marca.data && marca.data.length) bg(entregar(id, String(p.payer?.email || "")));
  return { status: "approved", id };
}

async function entregar(id: string, emailPagador: string) {
  const { data: row } = await sb.from("musicas").select("quiz,titulo,letra,completa_url,valor").eq("id", id).maybeSingle();
  if (!row) return;
  const q: any = row.quiz || {};
  const para = [...new Set([q.email, emailPagador].filter((e) => EMAIL_RE.test(String(e || ""))).map((e) => String(e).toLowerCase()))].join(", ");
  if (!row.completa_url) { await avisar(`PAGO sem música completa (${q.nome})`, `Pedido ${id}, e-mail ${para}. Mande a música à mão.`); return; }
  try {
    await mandar(para, `Sua música completa para ${q.nome} chegou`,
      `Olá!\n\nPagamento confirmado. Obrigado!\nAqui está a música completa que fizemos para ${q.nome} ("${row.titulo || "sua música"}"):\n${row.completa_url}\n\nAbra o link para ouvir. Para baixar e mandar no WhatsApp, use esta página (guarde o link):\n${siteDe(q)}?id=${id}\n\nLetra completa:\n\n${row.letra || ""}\n\nEsta música foi feita com inteligência artificial a partir das respostas que você deu.\n\n${marcaDe(q)}`, marcaDe(q));
    await salvar(id, { entregue_em: new Date().toISOString() });
    await avisar(`VENDA ${brl(Number(row.valor || PRECO()))} (${q.nome})`, `Pedido ${id}, e-mail ${para}. Música completa enviada sozinha.`);
  } catch (e) {
    await avisar(`PAGO mas o e-mail falhou (${q.nome})`, `Pedido ${id}, e-mail ${para}. Erro: ${errMsg(e)}\nLink da música completa: ${row.completa_url}`);
  }
}

// Rede de segurança: avisos perdidos do fal.ai e Pix pagos com a página fechada.
async function varrer() {
  const velho = new Date(Date.now() - 4 * 60000).toISOString(), recente = new Date(Date.now() - 6 * 3600000).toISOString();
  const { data } = await sb.from("musicas").select("id").in("status", ["gerando", "finalizando"]).lt("criado_em", velho).gt("criado_em", recente).limit(5);
  for (const r of data || []) await falConferir(r.id).catch((e) => console.error("varrer", r.id, e));
  const dois = new Date(Date.now() - 48 * 3600000).toISOString();
  const { data: pend } = await sb.from("musicas").select("mp_id").not("mp_id", "is", null).is("pago_em", null).gt("criado_em", dois).limit(5);
  for (const r of pend || []) await conferirPagamento(String(r.mp_id)).catch((e) => console.error("varrer mp", e));
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  const u = new URL(req.url), rota = u.pathname.split("/").pop();
  try {
    if (req.method === "POST" && rota === "quiz") {
      const d = await req.json().catch(() => ({})), q: any = {};
      if (d.produto === "presente") q.produto = "presente";
      q.para = Object.hasOwn(ePres(q) ? PARA_GERAL : PARA, String(d.para)) ? String(d.para) : "outro";
      q.ocasiao = Object.hasOwn(OCASIAO, String(d.ocasiao)) ? String(d.ocasiao) : "so_porque";
      q.estilo = Object.hasOwn(ESTILO, String(d.estilo)) ? String(d.estilo) : "sertanejo";
      q.clima = Object.hasOwn(CLIMA, String(d.clima)) ? String(d.clima) : "emocionante";
      q.voz = d.voz === "feminina" ? "feminina" : "masculina";
      if (d.teste_provedor === "ace" || d.teste_provedor === "minimax") q.provedor = d.teste_provedor; // só para testes comparativos
      q.nome = limpa(d.nome, 40);
      q.historia = limpa(d.historia, 1500);
      q.email = limpa(d.email, 120).toLowerCase();
      for (const k of ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "fbclid", "gclid", "vid", "fbc", "fbp"]) if (d[k]) q[k] = limpa(d[k], 300);
      if (!q.nome || q.historia.length < 20 || !EMAIL_RE.test(q.email)) return json({ erro: "Confira o nome, a história e o e-mail." }, 400);
      if (!(await liberado(req, "musica", 20, 60))) return json({ erro: MUITO }, 429);
      const { data, error } = await sb.from("musicas").insert({ quiz: q, etapa: ETAPAS[0], valor: PRECO() }).select("id").single();
      if (error) return json({ erro: "Não deu para salvar agora. Tente de novo." }, 500);
      bg(gerar(data.id, q).then(varrer));
      return json({ id: data.id });
    }

    if (rota === "falhook") {
      // Nunca confia no corpo: falConferir pergunta ao fal com a nossa chave.
      const id = u.searchParams.get("id") || "";
      if (!ID_RE.test(id) || u.searchParams.get("t") !== (await senhaAviso(id))) return json({ erro: "não autorizado" }, 401);
      bg(falConferir(id));
      return json({ ok: true });
    }

    if (rota === "mp") {
      // Aviso do Mercado Pago: ?data.id=123&type=payment ou {"type":"payment","data":{"id":"123"}}
      const b: any = await req.json().catch(() => ({}));
      const tipo = b?.type || u.searchParams.get("type") || u.searchParams.get("topic");
      const pid = b?.data?.id || u.searchParams.get("data.id") || u.searchParams.get("id");
      if (tipo === "payment" && pid) await conferirPagamento(String(pid));
      return json({ ok: true });
    }

    if (req.method === "POST" && rota === "pagar") {
      const b: any = await req.json().catch(() => ({}));
      const id = String(b.id || "");
      if (!ID_RE.test(id)) return json({ erro: "Pedido inválido." }, 400);
      if (!(await liberado(req, "musica_pagar", 10, 10))) return json({ erro: MUITO }, 429);
      const { data: row } = await sb.from("musicas").select("quiz,status,pago_em,valor").eq("id", id).maybeSingle();
      if (!row || row.status !== "pronta") return json({ erro: "A música ainda não está pronta." }, 400);
      if (row.pago_em) return json({ pago: true });
      const q: any = row.quiz || {};
      const email = EMAIL_RE.test(String(b.email || "")) ? String(b.email).trim().toLowerCase() : q.email;
      const valor = Number(row.valor || PRECO());
      const nome = `${marcaDe(q)} - música para ${q.nome}`.slice(0, 120);
      if (b.forma === "cartao") {
        const volta = `${siteDe(q)}?id=${id}&pago=cartao`;
        const pref = await mp("/checkout/preferences", {
          method: "POST",
          body: JSON.stringify({
            items: [{ title: nome, quantity: 1, unit_price: valor, currency_id: "BRL" }],
            payer: { email },
            external_reference: `musica|${id}`, metadata: { ...trkMeta(q), produto: prodDe(q) },
            notification_url: `${SB_URL}/functions/v1/musica/mp`,
            back_urls: { success: volta, pending: volta, failure: volta },
            auto_return: "approved",
            statement_descriptor: ePres(q) ? "CANCAOPRAQUEMAMA" : "CANCAODAESTRADA",
            payment_methods: { excluded_payment_types: [{ id: "ticket" }, { id: "atm" }], installments: 3 },
          }),
        });
        return json({ url: pref.init_point });
      }
      const vence = new Date(Date.now() + 30 * 60_000).toISOString().replace("Z", "+00:00");
      const p = await mp("/v1/payments", {
        method: "POST",
        headers: { "X-Idempotency-Key": crypto.randomUUID() },
        body: JSON.stringify({
          transaction_amount: valor, description: nome, payment_method_id: "pix", payer: { email },
          external_reference: `musica|${id}`, metadata: { ...trkMeta(q), produto: prodDe(q) }, notification_url: `${SB_URL}/functions/v1/musica/mp`, date_of_expiration: vence,
        }),
      });
      await salvar(id, { mp_id: String(p.id) });
      bg(painel(p, prodDe(q)));
      const td = p.point_of_interaction?.transaction_data || {};
      return json({ pagamento: String(p.id), copia_e_cola: td.qr_code, qr_base64: td.qr_code_base64, valor });
    }

    if (req.method === "POST" && rota === "conferir") {
      const b: any = await req.json().catch(() => ({}));
      const id = String(b.id || "");
      if (!ID_RE.test(id)) return json({ erro: "Pedido inválido." }, 400);
      if (!(await liberado(req, "musica_conferir", 400, 10))) return json({ erro: MUITO }, 429);
      const { data: row } = await sb.from("musicas").select("pago_em,mp_id").eq("id", id).maybeSingle();
      if (!row) return json({ status: "desconhecida" }, 404);
      if (row.pago_em) return json({ status: "approved" });
      const pid = /^\d+$/.test(String(b.pagamento || "")) ? String(b.pagamento) : row.mp_id;
      if (!pid) return json({ status: "pending" });
      const r = await conferirPagamento(String(pid));
      // um pagamento de outro pedido não serve para este
      return json({ status: r.id === id ? r.status : "pending" });
    }

    if (req.method === "POST" && rota === "ouvir-ia") {
      const b: any = await req.json().catch(() => ({}));
      const id = String(b.id || "");
      if (!ID_RE.test(id)) return json({ erro: "Pedido inválido." }, 400);
      if (!(await liberado(req, "musica_ouvido", 30, 10))) return json({ erro: MUITO }, 429);
      const o = await ouvirComIA(id, !!b.refazer);
      return o ? json(o) : json({ erro: "ainda não está pronta" }, 404);
    }
    if (rota === "oferta") {
      return json(emPromo() ? { promo: true, nome: PROMO_NOME(), ate: new Date(PROMO_ATE()).toISOString(), preco: PRECO_PROMO(), depois: PRECO_DEPOIS() } : { promo: false, preco: PRECO() });
    }
    if (rota === "recentes") {
      // Atividade recente de verdade, sem nome nem e-mail: só para quem, estilo e há quantos minutos ficou pronta.
      const desde = new Date(Date.now() - 48 * 3600000).toISOString();
      const { data } = await sb.from("musicas").select("quiz,meta,criado_em").eq("status", "pronta").gte("criado_em", desde).order("criado_em", { ascending: false }).limit(30);
      const lista = (data || []).filter((r: any) => !String(r.quiz?.utm_source || "").startsWith("teste") && ePres(r.quiz) === (u.searchParams.get("produto") === "presente")).slice(0, 10)
        .map((r: any) => ({ para: r.quiz?.para, estilo: r.quiz?.estilo, minutos: Math.max(1, Math.round((Date.now() - Number(r.meta?.pronta_em || Date.parse(r.criado_em))) / 60000)) }));
      return new Response(JSON.stringify({ lista }), { headers: { ...CORS, "Content-Type": "application/json", "Cache-Control": "public, max-age=60" } });
    }
    const id = u.searchParams.get("id") || "";
    if (!ID_RE.test(id)) return json({ erro: "Pedido inválido." }, 400);
    const { data: j } = await sb.from("musicas").select("id,status,progresso,etapa,criado_em,quiz,titulo,letra,previa_url,completa_url,pago_em,valor").eq("id", id).maybeSingle();
    if (!j) return json({ status: "desconhecida", progresso: 0, etapa: "" }, 404);

    if (rota === "status") {
      let st = j.status as string, prog = j.progresso as number, etp = j.etapa as string;
      const idade = (Date.now() - new Date(j.criado_em).getTime()) / 1000;
      if (st === "gerando" || st === "finalizando") {
        st = await falConferir(id).catch(() => "gerando");
        if (st === "pronta") { prog = 100; etp = PRONTA; }
        else if (st === "fila") { prog = 45; etp = NA_FILA; }
        else { st = "gerando"; prog = Math.min(94, Math.max(prog || 35, 20 + Math.round(idade * 0.55))); etp = ETAPAS[idade < 50 ? 2 : idade < 110 ? 3 : 4]; }
      } else if (st === "escrevendo") {
        st = "gerando"; prog = Math.max(prog || 4, Math.min(30, 4 + Math.round(idade * 1.5))); etp = ETAPAS[idade < 5 ? 0 : 1];
      }
      return json({ status: st, progresso: prog, etapa: etp, idade: Math.round(idade) });
    }
    if (rota === "ouvir") {
      if (j.status !== "pronta") return json({ erro: "ainda não está pronta" }, 404);
      const trecho = String(j.letra || "").split("\n").slice(0, 8).join("\n") + "\n…";
      const r: Record<string, unknown> = { nome: j.quiz?.nome, para: j.quiz?.para, estilo: j.quiz?.estilo, titulo: j.titulo, trecho, previa: j.previa_url, preco: Number(j.valor || PRECO()), pago: !!j.pago_em };
      // Depois de pago, a própria página entrega a música (se a pessoa errou o e-mail, não perde)
      if (j.pago_em && j.completa_url) {
        const arquivo = (String(j.titulo || "musica").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^A-Za-z0-9 ]+/g, "").trim().replace(/\s+/g, "-") || "musica") + ".mp3";
        r.completa = j.completa_url;
        r.baixar = j.completa_url + "?download=" + encodeURIComponent(arquivo);
        r.letra = j.letra;
        r.email = j.quiz?.email;
      }
      return json(r);
    }
    return json({ erro: "não encontrado" }, 404);
  } catch (e) {
    console.error(e);
    return json({ erro: "Não deu para continuar agora. Tente de novo em instantes." }, 500);
  }
});
