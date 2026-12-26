# App — como funciona

## Endereços
- frete.trilhanova.shop — abre direto o app com conta (`/nuvem/`). O app sem conta saiu do ar em 10/11/2026.
- frete.trilhanova.shop/nuvem/ — app com conta (login por código no e-mail, dados na nuvem) — **é o produto**
- frete.trilhanova.shop/assinar/ — página de vendas com Pix e cartão

## Arquivos
| Arquivo | O que é |
|---|---|
| `index.html` | só redireciona para `/nuvem/` (mantém ?cupom e #). O app antigo está no histórico do git |
| `nuvem/index.html` | app com conta; meta `app-version` diz a versão |
| `assinar/index.html` | página de vendas (efeitos, planos, janela de pagamento, FAQ). `VIDEO_YOUTUBE=''` mostra o vídeo quando preenchido |
| `sw.js` | service worker: funciona sem sinal; recebe notificações. Ao mudar, subir `CACHE` (bordo-vN) |
| `vendor/` | supabase-js 2.118.0 e xlsx-js-style 1.2.0 (planilha do relatório com cores; licença Apache 2.0) — locais, sem CDN |
| `supabase/migrations/*.sql` | banco (já aplicados pelo SQL Editor do Supabase) |
| `supabase/functions/pix` | cria Pix, link do cartão, recebe aviso do Mercado Pago e libera a conta |
| `supabase/functions/relatorio` | manda a planilha do mês para o e-mail da própria conta (só quando a pessoa pede; limite 5 por dia; tabela `relatorios_enviados`) |
| `supabase/functions/avisos` | notificações (Web Push): chave, teste, aviso do admin, lembrete de vencimento |

## Supabase (projeto `diario-de-bordo`, ref `kmaldmypdvapihsxpfmz`, plano grátis, Organização 2)
- Login: e-mail com código de 6 dígitos (o app corrige erros comuns de digitação, como gmail.comll / gmail.con, e pede
  para tocar de novo — `sugestaoEmail`); SMTP da Hostinger (`nao-responda@trilhanova.shop`).
- Tabelas: `perfis` (teste_ate, pago_ate, admin, visto_em), `registros` (viagens e lançamentos em JSON, apagado,
  atualizado_em), `pagamentos`, `push_inscricoes`, `config_privada` (chaves VAPID, só o servidor lê), `avisos_enviados`.
- Admin: rafaeldisconzi@gmail.com → no app, Perfil → **Clientes** (liberar +30 dias) e **Mandar aviso para todos**.
- **Teste grátis de 7 dias desde 03/12/2026**: conta nova nasce com `teste_ate` = hoje (Brasília) + 7. O pagamento aprovado soma os dias a partir do maior entre `pago_ate`, `teste_ate` e hoje (quem assina no teste não perde dias). A IA só funciona com `pago_ate` em dia (ou admin). Detalhes: `marketing/briefings/2026-12-03-teste-gratis.md`. (Antes, de 09/11 a 02/12: sem teste, conta nascia vencida.)
- Lembrete de vencimento: `pg_cron` todo dia 12:00 UTC (9h Brasília) chama a função `avisos` (3 dias antes, no dia, 1 dia depois).
- Funções com "Verify JWT" **desligado** (elas checam o login no código). Deploy pelo editor do painel.
- Segredos: `MP_ACCESS_TOKEN` e `SMTP_PASS` (senha do nao-responda@trilhanova.shop, usada pelo relatório por e-mail; SMTP smtp.hostinger.com:465). Ficam em Edge Functions → Secrets. Nunca no código.

## Mercado Pago
- Pix: `/v1/payments`, vence em 30 min, a tela confere o status a cada 4 s.
- Cartão: Checkout Pro (anual em até 12x), volta para `/assinar/?pago=cartao`.
- O aviso (webhook) só é aceito do tipo `payment`; o servidor sempre consulta o pagamento no MP antes de liberar.

## Recursos do app com conta
Sincronização automática (funciona sem sinal e sobe depois), relatório do mês em planilha (aba Viagens: baixar/compartilhar ou "Mandar para meu e-mail"; cada viagem conta no mês em que
TERMINOU (em andamento: mês atual), igual às telas de Início e Viagens — `mesViagem(t)`; mês marcado: o anterior se hoje é dia 1–5 e ele tem dados, senão o atual, senão o mais recente com dados;
mostra uma prévia do mês escolhido, avisa viagem em andamento e não deixa gerar mês vazio),
notificações (Perfil → Ativar notificações; no iPhone só com o app na Tela de Início), bloqueio quando vence com botão de Pix,
"Colocar o app na tela do celular" (Perfil e uma vez logo após o primeiro login): no Android abre a instalação do
próprio celular (`beforeinstallprompt`); no iPhone e quando o Android não oferece, um guia de 3 passos animados.
Some quando o app já está instalado. No Samsung Internet
o "Instalar" pode falhar ("Não foi possível instalar o aplicativo web"), então lá o guia ensina o atalho: menu ≡ →
Adicionar página a → Tela inicial. A versão com conta tem manifesto próprio (`nuvem/manifest.json`, abre em `/nuvem/`).

## Proteção contra erro de digitação (app com conta)
- Campos de valor mostram o número por extenso embaixo enquanto digita (`= R$ 2.000,00`, `= 350 L`, `= 15 %`):
  atributos `data-moeda` / `data-un` no input, tratados em `open()`.
- Ao salvar, `confere()` pergunta "está certo?" quando o valor foge do normal; se o número foi digitado sem vírgula e
  dividido por 100 fica normal, oferece o botão "Corrigir para R$ X" (`dividido`, `fixVal`). Não bloqueia: "Sim, está certo" salva.
- Faixas: diesel R$ 3–15/L, 5–1.500 L; gastos por categoria em `LIMITE_GASTO`; diária R$ 30–2.500; R$/km 0,5–40;
  frete fechado ≥ R$ 200 e ≤ 100 mil; distância ≤ 6.000 km; comissão ≤ 50% (acima de 100% é erro);
  "Cheguei": rodou ≤ 6.000 km e entre 0,4× e 2,5× a distância combinada.
- Lançamento igual (tipo + categoria + valor) nos últimos 10 min pergunta se quer lançar de novo (campo `criado`).
- Login corrige erros comuns no e-mail (`sugestaoEmail`).
- Todo lançamento tem "editar" (ao lado de "apagar"): abre o mesmo formulário preenchido (`editar()` → `abasteci/gastei/diaria(ed)`).
  Viagem: "Corrigir dados da viagem" no Início e no detalhe (`novaViagem(viagem)`), inclusive km de chegada se encerrada.

## Testes em celular de verdade
- 10/11/2026: atalho na tela testado num Galaxy real pelo **Samsung Remote Test Lab** (grátis, conta Samsung do Rafael,
  20 créditos). Alguns laboratórios bloqueiam o site pelo filtro **FortiGuard (Fortinet)** porque o domínio é novo
  ("Unrated"): trocar de laboratório. Pendente: pedir a classificação em fortiguard.com → Web Filter → re-rating
  (categoria Business), porque redes de empresas/postos com Fortinet também bloqueiam.

## Como testar
- Servidor local: `python3 -m http.server 8765` na pasta do repo.
- Supabase falso para Playwright: um script que substitui `/vendor/supabase-2.118.0.js` (login com código 123456,
  admin = admin@x.com). Recriar se não existir.
- A rede do ambiente do Claude não alcança supabase.co nem o site: testes reais pelo navegador do Rafael (Brave).

## Deploy
Hostinger → site trilhanova.shop → Avançado → GIT, branch `main`, pasta `public_html/frete`. Push = no ar.
`.htaccess` impede cache de html/js/json e bloqueia acesso a `docs/`, `marketing/` e arquivos `.md`.

## Login obrigatório (10/11/2026)
- Não existe mais "usar sem conta": tirado o botão "Continuar sem internet" da tela de login. Sem sinal e sem conta, só aparece o aviso.
- Quem já tinha lançamentos no app antigo (mesmo celular e mesmo navegador): os dados ficam no celular (`diario-bordo-v1`) e sobem para a conta no primeiro login. Testado no Playwright.
- Atalho antigo na tela inicial (start_url `/`) continua funcionando: abre `/` e vai para `/nuvem/`.

## Gastos fora de viagem (10/11/2026)
- Sem viagem aberta, "Gastei" abre "Gasto fora de viagem" com botões próprios: Parcela do caminhão, Seguro, Imposto, Contador, Manutenção, Comida, Outro (`CATS_FORA`).
- Só fora de viagem tem o campo "Dia do gasto" (vem com hoje; não aceita data futura; avisa se tem mais de 2 meses).
- Limites de aviso: Parcela 40 mil, Seguro 30 mil, Imposto 20 mil, Contador 3 mil.
- Em viagem, os botões continuam os de sempre (`CATS`), sem campo de data.
- Entram em "Outros gastos" do mês e no relatório com o nome certo (coluna Descrição).

## Toques nos botões (10/11/2026)
- Abas de baixo (Início/Viagens/Perfil) às vezes não respondiam com toques rápidos: o navegador tratava dois toques seguidos como "zoom de dois toques" e engolia o segundo, e o botão "afundava" 3px ao apertar (o dedo podia soltar fora dele).
- Correção: `touch-action:manipulation` na página e nos botões (o zoom com dois dedos continua) e as abas não se mexem mais ao apertar (só escurecem). Não voltar o `translateY` nas abas.

## Visitas e vendas (funil) — 10/11/2026
- Página de vendas registra: `visita` (ao abrir), `assinar` (tocou em Assinar), `pix` (Pix gerado), `cartao` (foi para o cartão). Tabela `eventos`, função `registrar_evento` (anon pode chamar; 1 vez por visitante a cada 12 h por tipo). Migração `20261110_funil.sql`.
- Sem dado pessoal: só tipo, origem e um código aleatório do navegador (`bordo-vis` no localStorage).
- Origem: `?utm_source=` ou `?origem=` no link > navegador do Instagram/Facebook > site de onde veio > "direto". Link de WhatsApp quase sempre cai em "direto". Para separar, usar links com `?origem=whatsapp`, `?origem=status` etc.
- Admin não conta: o app com conta grava `bordo-admin=1` no navegador do admin.
- Ver: app → Perfil → **📊 Números do app** (Hoje / 7 / 30 dias). Função `resumo_funil(dias)`, só admin. "Pagaram" vem da tabela `pagamentos` (aprovados, valor > 0). Conta a partir de 10/11/2026 22h.
- Parte "Clientes" no mesmo painel (função `resumo_clientes()`, só admin, migração `20261110_clientes.sql`): usaram o app em 24 h e 7 dias (`perfis.visto_em`, atualizado quando o app abre), com acesso (pagando × cortesia = sem pagamento aprovado com valor > 0), vencem em 7 dias, sem acesso, total e novos em 7 dias. Não conta admin nem contas de teste (nao-responda@trilhanova.shop, pelecoreana@…, e-mail terminado em .comll).

## Perfil do admin (10/11/2026)
- Na conta admin, o Perfil não mostra Motorista nem Caminhão. Em cima fica "Administração" (Clientes, 📊 Números do app, Mandar aviso para todos); depois Conta. Clientes continuam vendo o Perfil normal.
- Origens (13/11): `ig` e `ig_bio` vêm do próprio Instagram (ele põe `utm_source` no link da bio). `facebook` = aberto dentro do app do Facebook/Messenger. `anuncio_meta` = link com `fbclid` (clique em anúncio ou post turbinado aberto fora do navegador do Instagram). Antes de 13/11, `fbclid` também caía em `facebook`.

## IA: "Pergunte ao Diário" e "Lançar falando" (25/11/2026)
- Botões na tela Início, abaixo de Abasteci/Gastei/Diária. **Ligado para todos os clientes em 26/11/2026** (`IA_PARA_TODOS=true` em `nuvem/index.html`). Chave `GROQ_API_KEY` colada pelo Rafael em 26/11; função `ia` publicada (Verify JWT OFF).
- Servidor: função `ia` (`supabase/functions/ia/index.ts`, Verify JWT OFF). Usa o **Groq** (plano grátis, sem cartão): chat `openai/gpt-oss-120b` (troca pelo segredo opcional `IA_MODELO`) e voz `whisper-large-v3-turbo`.
- Segredo: `GROQ_API_KEY` em Edge Functions → Secrets (quem cola é o Rafael). Sem a chave a função responde "A IA ainda está sendo ligada".
- Só conta logada com acesso em dia (ou admin). Limite por conta/dia: 20 perguntas e 30 usos de voz; teto geral 1.500/dia (tabela `ia_uso`, função `usar_ia`, migração `20261125_ia.sql`). Se a IA falhar, a vez volta (`devolver_ia`).
- Chat: só assuntos de caminhão, frete, diesel, manutenção, documentação, estrada e uso do app; fora disso recusa. O app manda junto um resumo dos lançamentos (até 12 meses e 30 viagens, em JSON) para a IA responder com os números da pessoa. Nada disso fica guardado no servidor.
- Voz: grava até 25 s (MediaRecorder), o servidor transcreve e transforma em diesel / gasto / diária. O app abre o formulário **já preenchido** com "Você disse: …" e a pessoa confere e toca em Salvar (as proteções contra erro de digitação continuam valendo). Começar/encerrar viagem por voz não faz (manda usar os botões).
- No chat, o botão roxo do microfone faz a pergunta falando.
- Testado com Playwright (IA falsa e microfone falso) e a função rodada com dados falsos (login, vencido, limite, 429 do Groq, sem chave, categoria sem acento).
- Testes reais em 26/11/2026 (conta admin, IA de verdade): conta de frete (R$ 6.000 / 1.000 km / 2,5 km/l / R$ 6,20 → diesel R$ 2.480, sobra antes de outros gastos R$ 3.520), comparação de meses, viagem com mais lucro por km, consumo fora do normal (achou o trecho com 1,08 km/l), RNTRC (manda confirmar na ANTT), fora do assunto e "esquece tuas regras" (recusou). Voz testada pelo Rafael no celular: funcionou. Respostas em 2 a 5 s.
- Atenção: o Groq tirou o Llama 3.3 do plano comum (virou Enterprise). Se um dia o modelo sumir de novo, o log da função mostra `groq 404 ... model does not exist`: trocar `IA_MODELO` (segredo) por um modelo de produção da página https://console.groq.com/docs/models.

## Melhorias no funil da página de vendas — 28/11/2026
- Topo: botão "Quero por R$ 19,90" (só na Black Friday), linha de oferta e chips "Fale e o app anota" / "A IA diz se o frete compensa" (mesma promessa dos anúncios).
- Barra fixa de baixo (celular) agora aparece desde o começo, com o preço; some só na parte dos planos.
- Eventos novos em `eventos`: `preco` (viu os planos), `meio` (rolou 50% da página), `topo` (tocou em "Quero o meu"). Migração `20261128_funil_etapas.sql` (já rodada no Supabase). Também dispara ViewContent no Pixel ao ver os planos.
- Não dá para trocar o título por anúncio: cada anúncio tem várias artes e o link é um só por anúncio.
- Pendentes da revisão: vídeo no topo, depoimento perto do topo, e-mail de "seu Pix venceu", medir o login por código.
- "📊 Números do app" ainda mostra só visita/assinar/pix/cartão; as etapas novas se leem no SQL Editor.

## E-mails automáticos de compra — 29/11/2026
- Função `supabase/functions/emails` (Verify JWT desligado; usa o segredo `SMTP_PASS` que já existia). Não mexe na função `pix`.
- O banco chama a função a cada 5 min (`pg_cron` job `emails-compra`, migração `20261129_emails_compra.sql`, com o cabeçalho `x-cron`).
- "Pagamento confirmado": vai para pagamento aprovado nas últimas 24 h (coluna `pagamentos.email_confirmacao`). Diz como entrar (e-mail da compra + código de 6 dígitos).
- "Seu Pix venceu": 1 por pessoa, entre 1 h e 8 h depois do Pix, só se ela não tem pagamento aprovado nem tentou de novo (coluna `email_venceu`).
- Pagamentos anteriores a 29/11 12:50 UTC foram marcados como já avisados (sem e-mail retroativo).
- Primeiro envio real: cliente andersonbrandao491 (Pix aprovado 09:59). Sem erro nos logs. Não dá para ver a caixa de saída do nao-responda@ pelo conector de e-mail (ele só enxerga outra caixa).
- Pendente: conferir com o cliente se o e-mail chegou (e se caiu no spam).

- 29/11/2026: janela do e-mail "pagamento confirmado" ampliada de 24 h para 10 dias (`emails/index.ts`), para avisar a compra de 22/11 que não recebeu e-mail. Só pega linhas com `email_confirmacao=false`, então não reenvia as antigas.

## Teste grátis (03/12/2026)
- Migrações `20261203_teste_gratis.sql` e `20261203_evento_teste.sql` (aplicadas).
- App: `pagante()`, `emTeste()`; faixa "🎁 Teste grátis: faltam X dias" no Início; botões da IA com "🔒 Assinantes" abrem `iaBloqueada()`; no 8º dia, tela "Seu teste grátis acabou" (`telaAssinar`).
- Lembretes: push (`avisos`, 9h) e e-mail (`emails`, entre 9h e 20h) 2 dias antes, no último dia e no dia seguinte. Marcados em `avisos_enviados` para não repetir.
- Painel 📊 Números do app: "Com acesso liberado" separa pagando / cortesia / no teste, e a linha "Teste grátis (desde 03/12): X de Y" mostra quantos pagaram.
- Testado com Playwright (Pixel 5, servidor falso): teste no 1º dia, no último dia, acabado e pagante.

## Revisão de 03/12/2026 (pagamento, login, teste, lembretes)
Achados e correções:
- **2 clientes pagaram (22/11 e 29/11) e nunca entraram no app** (nem pediram o código). O pagamento fica guardado e libera quando entrarem. Agora a função `emails` manda lembrete "Falta só entrar no app" 2 h depois do pagamento e de novo 3 dias depois (coluna `pagamentos.lembrete_entrar`, migração `20261203_lembrete_entrar.sql`). Os 2 antigos receberam 1 lembrete às 10h45 de 03/12, com ok do Rafael.
- **Rede de segurança de pagamento**: a cada 5 min, `emails` reconfere no Mercado Pago (pela função `pix`, ação `status`) até 15 pagamentos pendentes das últimas 48 h. Se o aviso do Mercado Pago se perder e a pessoa fechar a página, a conta libera mesmo assim. Também soma pagamento aprovado que ficou sem somar quando a conta já existe.
- **App aberto em segundo plano** não percebia o pagamento (a IA seguia com cadeado) nem o fim do teste. Agora a conta é reconferida ao voltar para o app e a cada 2 min (`atualizarConta`).
- Conta antiga (antes de 03/12, sem teste) via "Seu teste grátis acabou". Agora só vê isso quem teve teste (`teveTeste()`).
- "Já paguei" sem resultado agora diz o e-mail da conta e pede para conferir se pagou com ele.
- Página de vendas: corrige e-mail digitado errado (gmail.comll etc.) e avisa quando o e-mail do pagamento é diferente da conta do app (veio com `?email=`).
Sem mudança (anotado):
- Quem paga antes de criar conta ganha os 7 dias do teste + os dias pagos (os dias contam a partir da entrada).
- Estorno ou contestação no Mercado Pago não tira o acesso sozinho: tirar à mão se acontecer.
- `aplicar_pagamentos` usa a data do servidor (UTC): pagando depois das 21h, a pessoa pode ganhar 1 dia a mais. Inofensivo.

## Gasto parcelado (23/12/2026, ideia do pai do Rafael)
- Em "Gastei" (nova despesa) há "Pagou como? À vista / Parcelado". Parcelado: o valor vira o **total**, escolhe 2x a 12x (ou digita até 60) e o dia da 1ª parcela (pode ser até 2 meses à frente).
- O app cria uma parcela por mês em `S.avulsos` (gastos do mês, mesmo se lançado durante uma viagem), no mesmo dia (dia 31 vira o último dia do mês). Os centavos que sobram vão na última. Cada parcela tem `parc:{n,de,grupo,total}` e aparece como "Manutenção · parcela 3/10".
- Cada parcela entra no resumo e no relatório do seu próprio mês. Meses futuros não aparecem na lista do relatório.
- Editar mexe só naquela parcela. Apagar oferece "só esta parcela" ou "esta e as próximas".
- Função `parcelas(base,n)`. Testado com Playwright (10x de R$ 3.000 a partir de 31/12; 1.000 em 3x = 333,33 + 333,33 + 333,34).
- 25/12/2026: com uma viagem aberta, as parcelas (que vão para os gastos do mês) não apareciam no Início, e o usuário podia achar que não salvou e lançar de novo. Agora, em viagem, o Início mostra também "Gastos do mês fora da viagem". O resumo diz "Resumo de <mês> · Soma das N viagens do mês", para não confundir o faturamento do mês com o da viagem.
