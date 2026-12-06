# Como instalar a skill "Modelar criativo"

Antes: crie sua conta em https://kie.ai, coloque créditos (US$ 5 dá pra um criativo) e copie sua **API Key**.
Opcional: uma conta no ElevenLabs com clonagem de voz, se quiser trocar a voz no fim.

## 1. Instalar
Abra o app do Claude, aba **Code**, conversa nova. Arraste o `bressan-modelar.zip` e escreva:
> instala essa skill

Ele instala o que faltar no computador (pedindo sua permissão) e abre um arquivo de texto pra você colar as
chaves: a da KIE na primeira linha, a do ElevenLabs na segunda (se tiver). Salve, feche e escreva "pronto".

## 2. Usar
Abra outra conversa nova, arraste o anúncio e escreva:
> /bressan-modelar modela esse anúncio

(O `/bressan-modelar` no começo garante que ele usa a skill.)

Ele te pergunta o que precisar, mostra o custo antes de gastar e entrega o vídeo pronto.

## Se der problema
- "ffmpeg não encontrado": feche e abra o Claude.
- "Falta a chave": escreva "abre o arquivo das chaves".
- "Saldo insuficiente": coloque créditos na KIE.
- A primeira vez demora mais: ele baixa o modelo de transcrição (~500 MB) uma vez só.
**Nunca cole sua chave na conversa nem mande pra ninguém.**

---
Instalação na mão (se preferir): instale o ffmpeg e o uv (Mac: `brew install ffmpeg uv` | Windows:
`winget install Gyan.FFmpeg` e `winget install astral-sh.uv` | Linux: `sudo apt install -y ffmpeg` e
`curl -LsSf https://astral.sh/uv/install.sh | sh`), descompacte a pasta em `~/.claude/skills/bressan-modelar`
e cole as chaves em `config/config.env` (copie do `config.env.exemplo`).
