# Briefing — Teste grátis de 7 dias (03/12/2026)

Feito pela sessão do app. Vale para as sessões de **página de vendas**, **Instagram/Facebook (páginas, bio, posts)** e
**anúncios/vídeos**. Leia junto com `CLAUDE.md`. Decisão do Rafael em 03/12/2026.

## O que mudou no app (já está no ar, 03/12/2026)
- **Toda conta nova ganha 7 dias grátis.** A pessoa entra só com o e-mail (recebe um código de 6 números). **Sem cartão e sem Pix.**
- **No teste ela usa o app inteiro, MENOS a IA.** "Lançar falando" e "Pergunte ao Diário" aparecem com "🔒 Assinantes".
  Ao tocar, abre "A IA é para assinantes" com o botão "Assinar por R$ 19,90".
- No topo do app aparece a faixa "🎁 Teste grátis: faltam X dias (até dd/mm). Assinar por R$ 19,90 e liberar a IA."
- **Quem assina durante o teste não perde os dias que faltam** (os 30 dias pagos começam depois do fim do teste).
- No 8º dia o app mostra "Seu teste grátis acabou", com o botão para assinar. **Os lançamentos ficam guardados**: pagou, volta tudo.
- Lembretes automáticos: e-mail (e notificação para quem ativou) 2 dias antes do fim, no último dia e no dia seguinte.
- Preço: **mensal R$ 19,90**, anual R$ 179,90. 7 dias de garantia continua valendo.
- Onde começar o teste: **https://frete.trilhanova.shop/nuvem/** (tela "Entrar" → e-mail → código). Não mostrar o domínio em vídeo.

## O que PODE e o que NÃO PODE dizer
Pode:
- "Teste 7 dias grátis. Sem cartão, sem Pix. Só o seu e-mail."
- "Gostou? Assine por R$ 19,90 por mês."
- "A IA (lançar falando e perguntar se o frete compensa) vem com a assinatura."

Não pode:
- Dizer que a IA está no teste grátis. **Não está.**
- Dizer "grátis para sempre" ou "sem pagar nada" sem explicar que são 7 dias.
- Dizer que cobra sozinho depois do teste. **Não cobra**: a pessoa decide se assina.
- Usar "R$ 24,90" ou "Black Friday" (acabou; o preço agora é R$ 19,90).

## Tarefa: sessão da PÁGINA DE VENDAS (`assinar/index.html`)
1. **Botão principal do topo** vira **"Testar 7 dias grátis"** e leva para `/nuvem/`.
   Embaixo dele: "Sem cartão · Sem Pix · Só o seu e-mail". O "Assinar" continua na seção de preços.
2. Barra fixa de baixo (`#barra`): botão "Testar grátis" (para `/nuvem/`) e o preço "R$ 19,90 por mês".
3. Seção da IA (`#ia`): acrescentar uma linha clara: **"A IA vem com a assinatura (não faz parte do teste grátis)."**
4. Seção de preços (`#preco`): acima dos cartões, "Comece com 7 dias grátis. Gostou? Escolha um plano." com um botão secundário
   "Testar grátis primeiro". Os botões "Assinar mensal/anual" continuam iguais (Pix e cartão).
5. Dúvidas: trocar/acrescentar
   - "Tem teste grátis?" → "Sim, 7 dias. Entre com seu e-mail, sem cartão e sem Pix. A IA é liberada quando você assina."
   - "Depois do teste cobra sozinho?" → "Não. No 8º dia o app pede a assinatura. Se não assinar, seus lançamentos ficam guardados."
   - Ajustar "Como funciona a IA?" para dizer que é para assinantes.
6. Contador de visitas: no clique em "Testar grátis", chamar `evento('teste')` (o banco já aceita o tipo `teste`, migração
   `20261203_evento_teste.sql`). Pedir à sessão do app para mostrar a linha "Tocaram em Testar grátis" no painel, se quiser.
7. Pixel do Meta: no clique "Testar grátis", disparar `fbq('track','StartTrial')` (opcional, sem valor).
8. Testar no celular (Playwright, Pixel 5) e conferir que não aparece "R$ 24,90" nem "Black Friday" em lugar nenhum.

## Tarefa: sessão do INSTAGRAM / PÁGINA DO FACEBOOK
1. **Bio do @appdiariodebordo**: trocar a chamada para algo como
   "Controle de frete, diesel e gastos 🚚 · Teste 7 dias grátis 👇" (lembrete: esta conta não aceita o emoji ✅ na bio).
2. **Página do Facebook "Diário de Bordo Caminhoneiro"**: botão de ação "Cadastre-se"/"Saiba mais" apontando para a página de vendas;
   na descrição, "Teste 7 dias grátis, sem cartão".
3. **Respostas automáticas do direct/Messenger** (as que mandam o link): acrescentar "Dá para testar 7 dias grátis, só com o e-mail."
4. **Destaque/Story fixo** "Teste grátis": 3 telas — (1) "7 dias grátis, sem cartão" (2) como entrar: e-mail → código
   (3) "Gostou? R$ 19,90 por mês. A IA vem com a assinatura." Dados inventados (Carlos, Scania R 450, ABC 1D23).
5. Post fixado novo: "Agora dá para testar 7 dias grátis" (carrossel curto). Mudar bio/página/respostas pelo Chrome só com o ok do Rafael.

## Tarefa: sessão de ANÚNCIOS / VÍDEOS
1. Trocar o fechamento dos criativos: de "R$ 24,90/mês" para **"Teste 7 dias grátis"** (e, se couber, "depois R$ 19,90/mês").
2. Ganchos que combinam com teste: "Testa 7 dias sem pagar nada e vê quanto sobrou da tua viagem."
3. Nos anúncios de IA: deixar claro "a IA vem na assinatura". Não prometer IA no teste.
4. Medir: no app, Perfil → 📊 Números do app mostra **"Teste grátis (desde 03/12): X de Y pagaram"**. Esse é o número que importa
   (não os inícios de compra). Em 2 semanas, comparar com antes (cerca de 1 venda a cada 10 inícios de compra).
5. Nada de gastar sem o ok do Rafael (regra de `docs/anuncios.md`).

## Para a sessão do app (registro técnico)
- Migração `supabase/migrations/20261203_teste_gratis.sql` (aplicada em 03/12): `perfis.teste_ate` padrão = hoje (Brasília) + 7;
  `aplicar_pagamentos` soma os dias pagos a partir do maior entre `pago_ate`, `teste_ate` e hoje; `resumo_clientes` com
  `em_teste`, `teste_inicios`, `teste_pagaram`, `teste_acabaram`.
- Função `ia`: só `pago_ate >= hoje` ou admin (403 "A IA é para assinantes"). Funções `avisos` e `emails` com lembretes do teste
  (`teste2`, `teste0`, `testefim` / `email_teste2`, `email_teste0`, `email_testefim` em `avisos_enviados`; e-mails das 9h às 20h).
- App (`nuvem/index.html`): `pagante()`, `emTeste()`, faixa do teste em `avisoAcesso()`, tela "Seu teste grátis acabou" em
  `telaAssinar()`, `iaBloqueada()` e cadeado nos botões da IA.
