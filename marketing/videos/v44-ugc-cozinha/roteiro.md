# V44 — UGC na cozinha (06/12/2026)
Pessoa do Grok (mesmo ator, cadeira normal, cozinha) + **voz do ElevenLabs** (Voice Changer, Arnold - Br, modelo Multilingual v2) + cards, legenda, tela do app e tela final. 26,8 s.
| Clipe | Fala |
|---|---|
| 1 (10 s) | "Antes de aceitar esse frete, vê se compensa. Frete de seis mil reais, mil quilômetros. Só de diesel são dois mil quatrocentos e oitenta." |
| 2 (8 s) | "Sobra três mil quinhentos e vinte reais antes dos outros gastos. No app, a conta fecha sozinha." |
| 3 (8 s) | "Testa sete dias grátis, sem cartão. Dezenove e noventa por mês. Comenta APP." |
Conta: 1.000 km ÷ 2,5 = 400 L × R$ 6,20 = R$ 2.480; 6.000 − 2.480 = 3.520. Rodapé "Números de exemplo" o vídeo todo. Sem depoimento falso, sem nome do app na fala.
## Lições
- **Cabine de caminhão no Grok saiu errada** (vidro traseiro, ar de carro). Rafael reprovou duas vezes. Trocar para cenário simples (cadeira, cozinha) funciona melhor.
- Voz: o Grok fala com voz de IA. Fluxo: extrair o áudio do clipe (mp3) → ElevenLabs > Voice Changer (enviar com `file_upload`, voz Arnold - Br, modelo Multilingual v2) → menu de download > "Download with original name" → pegar em Downloads. Mantém tempo e boca do clipe.
- Tempos da legenda: vêm das pausas reais do áudio novo (energia do áudio), sem transcrição automática (sem Whisper no ambiente). **Conferir de ouvido** se o ator disse as palavras certas.
- `montar.py` = corte + cards + legenda + música + efeitos (render ~3 min). Clipes e vozes ficam em `fontes/`.
