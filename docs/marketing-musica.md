# Marketing e anúncios — Canção da Estrada (/musica)

Responsável: agente `marketing-musica` (`.claude/agents/marketing-musica.md`), criado em 08/12/2026 a pedido do Rafael.
Ele pode usar o navegador do Rafael (ChatGPT, Grok, ElevenLabs com ok, Meta Ads sem gastar) e as skills do Project.

## Referências do Rafael (08/12/2026)
`marketing/musica/referencias/` (pasta bloqueada no site):
- `ref-casal-9-90-a.png` — "MÚSICA PERSONALIZADA PARA CASAL", casal abraçado, corações e notas, "R$ 9,90", "Entrega em 1h".
- `ref-casal-9-90-b.png` — "TRANSFORME SEU AMOR EM UMA MÚSICA", casal no parque com bilhete, selo vermelho "R$ 9,90", botão "Faça sua declaração".
- As duas rodam como **imagem parada com música de IA tocando de fundo** (Facebook/Instagram).
- O que NÃO copiar: "entrega em 1h / 15 minutos" (não é nosso caso), casal genérico (nosso público é caminhoneiro e família).

## Fatos para anúncio
Prévia grátis de 60 s em ~3 min, sem cartão · R$ 14,90 pagamento único · Pix ou cartão · música completa na hora (baixar + e-mail) ·
para esposa, filhos, mãe, pai caminhoneiro, marido caminhoneiro, amigo, ou a própria história.

## Músicas aprovadas para anúncio
Regra do Rafael (08/12/2026): música de anúncio sem nada que a IA pronuncie errado (números, siglas, "boleia", "churrasco", palavras difíceis).
Só entra aqui o que ele ouviu e aprovou.

| Música | Estilo | Link da prévia | Aprovada em |
|---|---|---|---|
| "O Caminho de Volta" (para a esposa) — ouvido 97 | sertanejo romântico | previa/2333bf70-f070-411b-8c57-888fb28f8897.mp3 | **aprovada 08/12** (M01) |
| "Obrigado, Pai" (gospel, voz feminina) — ouvido 100 | gospel | previa/27f96d04-a93d-4130-8f4f-f1af3517be18.mp3 | **aprovada 08/12** (M03) |
| Pai chegando para os filhos (sertanejo) — ouvido 98 | sertanejo | previa/c0c2d9ea-a62e-40d1-875f-86d18811a995.mp3 | **aprovada 08/12** (M02) |

## Registro de criativos
| Id | Data | Gancho | Imagem | Música de fundo | Status |
|---|---|---|---|---|---|
| M01 | 08/12/2026 | "Sua história na estrada virou música" (esposa/família) | casal abraçado ao lado de caminhão vermelho, pôr do sol | "Boa Noite às Nove" (modão), 25–40 s — **música provisória** | rascunho no Meta sem vídeo (08/12) |
| M02 | 08/12/2026 | "Ele roda o Brasil. Mande uma música para ele" (filhos → pai) | filhos correndo para o pai, caminhão azul, casa do interior | "Pedrinha pra Luísa" (sertanejo), 25,5–40,5 s — **música provisória** | rascunho no Meta sem vídeo (08/12) |
| M03 | 08/12/2026 | "Para quem espera em casa e para quem está na estrada" (homenagem) | caminhoneiro grisalho ouvindo no celular, emocionado, posto ao entardecer | "Obrigada, Seu Antônio" (gospel), 28–43 s — **música provisória** | rascunho no Meta sem vídeo (08/12) |

Arquivos: `marketing/musica/criativos/2026-12-08/` — `M0x.png` (1080x1920), `M0x.mp4` (15 s, H.264/AAC, 25 fps),
`M0x-texto.md` (texto principal, título, descrição, link com UTM), `fundos/M0x-fundo.png` (imagem sem texto do ChatGPT).
- **Refazer o texto da imagem:** `python3 criativo.py fundos/M01-fundo.png M01.png M01` (textos no topo do `criativo.py`).
- **Trocar a música** (prévias atuais têm erro de pronúncia: "bolêia", "churasco", números): gerar prévia nova no funil e rodar
  `./montar.sh M01.png nova.mp3 M01.mp4 INICIO 15` (INICIO = segundo onde começa o refrão).
- M01: a imagem do ChatGPT tinha uma "perna a mais" atrás do casal; foi apagada no PIL (fica uma sombra leve entre as pernas).
- Como as imagens/músicas vieram do navegador para o workspace: captura de tela sem perda (zoom do Claude in Chrome)
  da imagem em tamanho real, em 2 partes coladas; as prévias vieram codificadas em pixels e conferidas por SHA-256.

## 08/12/2026 — pack corrigido (v2)
- M01, M02, M03 refeitos com música limpa (sem número, sigla, boleia; nota do ouvido 97–100), 15 s do trecho mais forte, fade.
- Montados **no Chrome do Rafael** (canvas + MediaRecorder, MP4 H.264) e salvos na pasta Downloads dele como
  `Cancao-da-Estrada-M01.mp4` etc. (o servidor do Claude não alcança o Supabase para baixar o áudio).
- Imagens e textos iguais ao lote 1 (`marketing/musica/criativos/2026-12-08/`).

## Campanha Meta (rascunho) 08/12/2026
**Nada publicado, nada gasto.** Tudo em rascunho no Gerenciador (conta 1143873108021402, portfólio 1887043969139469).

| Nível | Nome | ID | Como ficou |
|---|---|---|---|
| Campanha | Música - Teste Canção da Estrada - dez/26 | 120251819601460235 | Vendas, Advantage+ (orçamento da campanha) **R$ 20/dia**; "aumentar orçamento" automático NÃO ligado |
| Conjunto | Família de caminhoneiro 25-60 | 120251819601470235 | Site; pixel "Diario de Bordo - Site" (2259208501675823); evento **Iniciar finalização da compra**; qua 09/12 07:00 → sáb 12/12 23:59; Brasil; idade mínima 25 (controle) e sugestão 25–60; todos os gêneros; posicionamentos Advantage+ |
| Anúncio | M01 - Sua história na estrada virou música (esposa) | 120251819601480235 | link + UTM ok, **sem vídeo e sem texto** |
| Anúncio | M02 - Ele roda o Brasil (filhos para o pai) | 120251819680940235 | link + UTM ok, **sem vídeo e sem texto** |
| Anúncio | M03 - Música personalizada para caminhoneiro (homenagem) | 120251819684800235 | link + UTM ok, **sem vídeo e sem texto** |

- Identidade: Página "Diário de Bordo Caminhoneiro" + Instagram @appdiariodebordo (a mesma dos anúncios do app).
- Link: `https://frete.trilhanova.shop/musica/`; Parâmetros de URL: `utm_source=meta&utm_medium=pago&utm_campaign=musica_dez&utm_content=M01` (M02, M03).
- Destinos personalizados (otimizar destino, loja, navegação, complementos) desativados. Links de site desativados. Botão: Saiba mais (escolher de novo ao pôr o vídeo).
- Interesses (só sugestão Advantage+): empregador "caminhoneiro" e "motorista de caminhao", Trucks (vehicles)/Caminhões, Scania, Transporte rodoviário, Volvo Trucks.
- **Por que sem vídeo:** os vídeos v2 estão só na pasta Downloads do PC do Rafael e o Claude não tem acesso a ela (nenhuma pasta conectada). O lote 1 do workspace tem música provisória (reprovada), então não foi usado.
- **Por que sem texto:** o editor da Meta só guarda texto depois de escolher a mídia. Textos prontos abaixo para colar.

### Falta (Rafael, pelo PC)
1. Abrir cada anúncio → Configurar criativo → Anúncio em vídeo → Carregar → `Cancao-da-Estrada-M0x.mp4` da pasta Downloads.
2. Colar texto principal, título e descrição abaixo; botão "Saiba mais".
3. Em Aprimoramentos: deixar tudo desligado (principalmente **música** e "adicionar sobreposições/geração de vídeo"). Se aparecer rótulo "Conteúdo gerado por IA", marcar.
4. Conferir datas (09/12 07:00 → 12/12 23:59), colocar saldo e publicar **a campanha inteira** (o "Publicar" do editor pode publicar só o item aberto: conferir os 3).
5. Aviso: as campanhas antigas estão com "Erro no pagamento" (saldo pré-pago zerado). Sem saldo, nada roda.

### Textos para colar
**M01** — Título: `Sua história na estrada virou música` · Descrição: `Prévia grátis. Só paga se gostar: R$ 14,90.`
```
Ele passa a semana na estrada. Quem ama espera em casa. 🚛❤️

Agora essa história pode virar uma música só de vocês.
Conte como é a vida na estrada, a saudade, o reencontro… e a gente transforma em canção, com o nome de vocês.

🎧 Ouça uma prévia grátis em uns 3 minutos, sem cartão.
💛 Gostou? A música completa sai por R$ 14,90 (Pix ou cartão) e chega na hora.

Modão, sertanejo, gospel, forró, pagode ou rock de estrada. Você escolhe.

Música e imagens criadas com IA — exemplo.
```
**M02** — Título: `Ele roda o Brasil. Mande uma música para ele` · Descrição: `Ouça a prévia grátis antes de pagar.`
```
Ele roda o Brasil para colocar comida na mesa. 🚛
Que tal mandar uma música feita só para ele?

Conte para a gente quem ele é, as viagens, a saudade das crianças, o dia que ele chega em casa… e a gente transforma tudo em canção, com o nome dele.

🎧 Prévia grátis em uns 3 minutos, sem cartão.
💛 A música completa sai por R$ 14,90 (Pix ou cartão) e chega na hora para baixar e mandar no WhatsApp.

Música e imagens criadas com IA — exemplo.
```
**M03** — Título: `Música personalizada para caminhoneiro` · Descrição: `Prévia grátis. R$ 14,90 a completa.`
```
Tem homem que passou a vida inteira na estrada. 🛣️
Já pensou ver ele ouvindo uma música que conta a história dele?

Pra presentear quem vive na estrada: responda umas perguntas sobre ele (o caminhão, as viagens, a família) e a gente faz a canção com o nome dele.

🎧 Ouça uma prévia grátis em uns 3 minutos, sem cartão.
💛 Gostou? A completa sai por R$ 14,90, pagamento único no Pix ou cartão, e chega na hora.

Música e imagens criadas com IA — exemplo.
```

### Conselho do Muse 08/12 (IA da Meta, aceito pelo coordenador)
1. **Evento Lead** em vez de InitiateCheckout (pixel sem histórico + R$ 20/dia). **Não deu:** no objetivo Vendas o editor diz que "Lead" só existe com objetivo de Leads. Ficou InitiateCheckout. Se quiser Lead, tem que ser campanha nova com objetivo Leads.
2. Linha "Música e imagens criadas com IA — exemplo." no fim de cada texto: **feito** nos textos acima. Rótulo de IA no editor: só aparece depois da mídia (passo Aprimoramentos) — conferir ao subir o vídeo.
3. Nada de falar do atributo da pessoa: M01 trocou "Você espera em casa" por "Quem ama espera em casa"; M03 trocou "Música personalizada para caminhoneiro: você responde…" por "Pra presentear quem vive na estrada: responda…". M02 já estava ok.
4. Público aberto: 25–60, Brasil, todos os gêneros, interesses só como sugestão Advantage+: **feito**.

## Anúncios no ar (08/12/2026, 18h48)
- Campanha "Música - Teste Canção da Estrada - dez/26" (Vendas, R$ 20/dia), conjunto "Família de caminhoneiro 25-60". Publicada pelo Rafael em 08/12; 8 anúncios em análise da Meta.
- **M01, M02, M03:** imagens/vídeos de exemplo (textos acima).
- **R1 a R5:** as 5 reações que o Rafael gravou e editou (cortadas em ~45 s + 4 s de tela final, 1080x1920). Arquivos em Downloads\anuncios\ (Reacao-1..5-final.mp4) e `Textos-dos-anuncios.txt`.
- Texto das reações: "Ele ouviu a música feita com a história dele. Olha a reação. / Responda 8 perguntas, ouça a prévia grátis e só pague se gostar. / R$ 14,90 só até 24/12. Depois R$ 24,90. / Reação a uma música personalizada feita com IA." Título "Uma música feita com a história dele"; descrição "Prévia grátis. Pix ou cartão."; botão "Saiba mais"; aprimoramentos da Meta desligados.
- **Regra:** nas reações, sempre dizer "reação a uma música personalizada feita com IA". Nunca dizer que são clientes da Canção da Estrada.
- Os vídeos mostram a marca antiga "Músicas Personalizada / Melodya" (empresa antiga do Rafael, ok para ele).
- Saldo: a tela de cobrança mostrava R$ 0,00 às 18h45; o Rafael disse que colocou saldo. Conferir se entrou.
- **Próximo passo:** em 1–2 dias ver vendas, custo por compra e se algum anúncio foi recusado. Preço sobe para R$ 24,90 em 24/12 (trocar o texto dos anúncios).

## 12/12/2026 — 3 vídeos novos (V1, V2, V3) a pedido do Rafael
- Referência: anúncio patrocinado de "suasmusicaspersonalizadas" (Reels de 57 s, R$ 19,90). Áudio gravado pelo Chrome e transcrito: narrador lendo a lista de recursos
  ("Quer fazer uma música? Daquelas que emocionam de verdade..."), sem pessoa, sem emoção, sem preço no vídeo. Nos comentários: só "quanto?" e pedidos de música grátis.
- Nossos 3 vídeos (voz ElevenLabs Arnold-Br, aprovada pelo Rafael em 12/12; música aprovada M01/M02/M03 baixinha por trás; legenda palavra a palavra; cartão final com R$ 14,90):
  V1 "O pai chegou" (23 s), V2 "Presente de Natal" (21 s, cita "só até 24/12"), V3 "Qual história" (21 s, pergunta nos comentários).
- Arquivos e script: `marketing/musica/videos/2026-12-12/`. **Nada publicado no Meta.**
- V2 cita o prazo 24/12: tirar do ar depois dessa data.
