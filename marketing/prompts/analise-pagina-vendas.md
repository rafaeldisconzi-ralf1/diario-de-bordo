# Prompt: análise da página de vendas do Diário de Bordo

Adaptado em 07/12/2026 de um prompt genérico de análise de página de vendas. Use quando quiser uma revisão nova da
página (depois de mudanças grandes ou antes de ligar anúncio). Primeira análise:
https://claude.ai/artifact/8utC45mU11trxSDJNTwfkQ

---

Atue como especialista em copy, conversão (CRO), oferta e anúncios no Meta, com foco em produto barato de
assinatura para público simples.

**O produto:** Diário de Bordo, app web (PWA) para caminhoneiro lançar frete, diesel, gastos e diárias e ver quanto
sobrou. Assinatura de R$ 19,90/mês ou R$ 179,90/ano (Pix ou cartão, Mercado Pago). Teste grátis de 7 dias sem
cartão desde 03/12/2026; a IA (Lançar falando e Pergunte ao Diário) é só para quem assina. Garantia de 7 dias.
Público: motoristas e donos de caminhão, pouca intimidade com tecnologia, leem pouco, usam o celular.
Quase todo o tráfego vem de anúncio no Instagram/Facebook (Reels).

**Página:** https://frete.trilhanova.shop/assinar/ (código em `assinar/index.html` do repositório).

## 1. Leia a página inteira no celular
Abra no Playwright como celular (Pixel 5), role do topo ao fim, tire print de cada tela e abra todas as dúvidas.
Olhe: título, subtítulo, primeira tela, tela do app, IA, benefícios, depoimentos, preço, garantia, dúvidas,
botões, barra fixa, visual e leitura no celular. Se houver vídeo, assista; se não der, diga. Não invente nada.

## 2. Pegue os números reais
No banco (Supabase, SQL Editor, só leitura): tabela `eventos` (pessoas diferentes por tipo: visita, meio, preco,
topo, assinar, teste, pix, cartao; por período e por origem), `pagamentos` aprovados com valor > 0, contas novas
em `perfis` e quantas lançaram algo em `registros`. Monte o funil: visitas → metade → preço → Testar/Assinar →
conta criada → usou o app → pagou. Diga de onde vem cada número.

## 3. Notas de 0 a 10 (uma casa decimal)
0–2 muito fraco · 3–4 fraco · 5–6 mediano · 7–8 bom · 9 excelente · 10 excepcional.
Itens: título, subtítulo, primeira tela, demonstração do app, clareza, benefícios, diferenciais (contra caderninho,
planilha e apps grátis), fala com o público, argumentos, depoimentos, preço e valor, ancoragem, garantia, quebra
de objeções, dúvidas, botões, visual, celular, ordem das seções, vídeo (se houver).
Não dê nota para o que não faz sentido aqui (bônus, escassez, urgência inventada). Tabela: Elemento · Nota · Por quê.
Nota da estrutura = média dos itens que se aplicam (mostre a conta).

## 4. Oferta, pontos fortes, pontos fracos, Meta Ads, veredito
- Oferta: o que recebe, valor x preço, risco, impulso, tráfego frio, escala. Nota.
- Lembre: com o teste grátis a venda acontece dentro do app no 7º dia. Avalie também o caminho
  "Testar grátis → login por código no e-mail → primeiro uso".
- Pontos fracos em ordem de impacto: o que está errado, por quê, como corrigir (com o texto sugerido), impacto e
  como medir no painel 📊.
- Meta Ads: criativos, ganchos que já funcionaram (ver `docs/marketing.md` e `docs/anuncios.md`), combinação
  anúncio x página. Sem inventar custo por venda.
- Veredito: a oferta é boa? Está pronta para anúncio? O que mais trava? As 3 mudanças. Notas: página, estrutura,
  oferta, vídeo, Meta Ads, geral (média simples, sem contar o mesmo problema duas vezes).

## Regras
- Português simples, frases curtas. Sincero, sem nota alta para agradar e sem defeito inventado.
- Separe fato (visto ou medido), interpretação e hipótese.
- Nunca dados reais de clientes. Exemplos com Carlos, Scania R 450, placa ABC 1D23.
- Depoimento só real e com autorização. Não usar "único app" nem promessa que o app não cumpre.
- Não mexer na página sem o ok do Rafael. Entregar a análise como documento e anotar em `docs/marketing.md`.
