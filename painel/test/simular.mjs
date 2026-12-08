// Teste local com dados inventados (motorista Carlos). Uso: node test/simular.mjs [url]
const B = process.argv[2] || "http://localhost:8799";
const O = "https://frete.trilhanova.shop";
let falhas = 0;
const ok = (c, m) => { console.log((c ? "OK   " : "FALHA") + " " + m); if (!c) falhas++; };
const ev = (b, ua = "Mozilla/5.0 (iPhone) Safari") => fetch(B + "/api/ev", { method: "POST", headers: { origin: O, "user-agent": ua, "content-type": "text/plain" }, body: JSON.stringify(b) }).then((r) => r.json());
const mp = (p, extra) => fetch(B + "/api/mp?k=chave-de-teste-webhook", { method: "POST", body: JSON.stringify({ p, extra }) }).then((r) => r.json());
const pay = (id, status, email) => ({ id, status, transaction_amount: 14.9, payment_type_id: "bank_transfer", payment_method_id: "pix",
  transaction_details: { net_received_amount: 14.45 }, payer: { email, first_name: "Carlos", last_name: "Teste", phone: { area_code: "55", number: "999990000" } } });

ok((await fetch(B + "/")).status === 404, "sem chave = 404");
ok((await fetch(B + "/api/mp?k=errada", { method: "POST", body: "{}" })).status === 404, "webhook com chave errada = 404");
const s = await (await fetch(B + "/s.js")).text();
ok(s.includes("fbq") && s.includes(B), "script da página sai com o endereço do Worker");

ok((await ev({ vid: "v1", ev: "PageView", eid: "e1", fbclid: "ABC", fbc: "fb.1.1.ABC", fbp: "fb.1.1.111", utm_content: "120251823636620235", utm_campaign: "999", path: "/musica/" })).ok, "PageView grava visita");
const bot = await ev({ vid: "v2", ev: "PageView", eid: "e2", path: "/musica/" }, "facebookexternalhit/1.1");
ok(bot.bot === true, "robô é marcado e fica fora da conta");
const x = await ev({ vid: "v1", ev: "InitiateCheckout", eid: "e3", path: "/musica/" });
ok(x.ok, "InitiateCheckout grava");
ok((await fetch(B + "/api/ev", { method: "POST", headers: { origin: "https://outro.com" }, body: "{}" })).status === 403, "origem não permitida = 403");

// Venda sem UTM, só com o fbclid -> recupera pela visita
const r1 = await mp(pay(1001, "approved", "carlos@teste.com"), { product: "musica", fbc: "fb.1.1.ABC" });
ok(r1.origem === "recuperada pela visita", "venda sem UTM recupera origem pela visita");
const r1b = await mp(pay(1001, "approved", "carlos@teste.com"), { product: "musica" });
ok(r1b.repetido === true, "aviso repetido é ignorado");
// Upsell do mesmo e-mail sem nada -> herda
const r2 = await mp(pay(1002, "approved", "carlos@teste.com"), { product: "musica", is_bump: true });
ok(r2.origem === "herdada", "upsell sem UTM herda do último pedido do e-mail");
// Pix pendente guarda nome/telefone; aprovado apaga
await mp(pay(1003, "pending", "maria@teste.com"), { product: "musica" });
await mp(pay(1003, "approved", "maria@teste.com"), { product: "musica" });
const r3 = await mp(pay(1004, "approved", "joao@teste.com"), { product: "app_mensal", utm_content: "120251823636630235", utm_campaign: "5" });
ok(r3.origem === "direto", "venda com UTM = direto");
console.log(falhas ? `\n${falhas} falha(s)` : "\nTudo certo.");
process.exit(falhas ? 1 : 0);
