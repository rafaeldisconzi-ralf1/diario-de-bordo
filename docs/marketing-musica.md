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
| — | — | — | nenhuma ainda (M01–M03 usam música provisória) |

## Registro de criativos
| Id | Data | Gancho | Imagem | Música de fundo | Status |
|---|---|---|---|---|---|
| M01 | 08/12/2026 | "Sua história na estrada virou música" (esposa/família) | casal abraçado ao lado de caminhão vermelho, pôr do sol | "Boa Noite às Nove" (modão), 25–40 s — **música provisória** | pronto, não subido |
| M02 | 08/12/2026 | "Ele roda o Brasil. Mande uma música para ele" (filhos → pai) | filhos correndo para o pai, caminhão azul, casa do interior | "Pedrinha pra Luísa" (sertanejo), 25,5–40,5 s — **música provisória** | pronto, não subido |
| M03 | 08/12/2026 | "Para quem espera em casa e para quem está na estrada" (homenagem) | caminhoneiro grisalho ouvindo no celular, emocionado, posto ao entardecer | "Obrigada, Seu Antônio" (gospel), 28–43 s — **música provisória** | pronto, não subido |

Arquivos: `marketing/musica/criativos/2026-12-08/` — `M0x.png` (1080x1920), `M0x.mp4` (15 s, H.264/AAC, 25 fps),
`M0x-texto.md` (texto principal, título, descrição, link com UTM), `fundos/M0x-fundo.png` (imagem sem texto do ChatGPT).
- **Refazer o texto da imagem:** `python3 criativo.py fundos/M01-fundo.png M01.png M01` (textos no topo do `criativo.py`).
- **Trocar a música** (prévias atuais têm erro de pronúncia: "bolêia", "churasco", números): gerar prévia nova no funil e rodar
  `./montar.sh M01.png nova.mp3 M01.mp4 INICIO 15` (INICIO = segundo onde começa o refrão).
- M01: a imagem do ChatGPT tinha uma "perna a mais" atrás do casal; foi apagada no PIL (fica uma sombra leve entre as pernas).
- Como as imagens/músicas vieram do navegador para o workspace: captura de tela sem perda (zoom do Claude in Chrome)
  da imagem em tamanho real, em 2 partes coladas; as prévias vieram codificadas em pixels e conferidas por SHA-256.
