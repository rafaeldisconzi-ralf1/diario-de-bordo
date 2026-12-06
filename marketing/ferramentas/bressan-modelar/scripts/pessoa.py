# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["pillow"]
# ///
"""Passo 3: cria a pessoa nova a partir de um quadro REAL do anúncio original (troca de identidade).
O quadro real dá a pose, o enquadramento e a "cara de celular"; o prompt troca o rosto, o cabelo, a roupa, os
acessórios e o cômodo por outros, mantendo a pele e a luz imperfeitas. Foi o que deu a foto mais real nos testes
(gerar do zero fica artificial).

Uso:
  uv run pessoa.py <pasta> <quadro_ref.png> [--sim]            -> 3 pessoas diferentes (opcoes.jpg)
  uv run pessoa.py <pasta> --refinar <opcao.png> [--sim]       -> 2 variações mais naturais da escolhida
  uv run pessoa.py <pasta> --outro-cenario <escolhida.png> <quadro_ref.png> [--sim]
      -> a MESMA pessoa em outra pose/cena do original (ex.: deitada no sofá com fone): o quadro dá só a pose e o
         enquadramento; o rosto, a roupa e o cômodo vêm da escolhida.
  --modelo gpt (padrão, GPT Image 2.6, ~7,5 créditos por imagem) ou --modelo seedream (Seedream 5.5, ~7,7, cores
  mais vivas). Também dá pra pôr "modelo_imagem" no projeto.
  Anúncio com mais de uma pessoa: --quem <nome> e "pessoas": {"<nome>": {...}} no projeto.json.
Campos usados de "pessoa" (ou "pessoas.<nome>"): "aparencia" (vale pras 3 opções, ex.: "clearly Brazilian, around 40"),
"opcoes" (3 descrições bem diferentes), "roupa", "acao2" (a pose do --outro-cenario). "manter_cenario": true no projeto
mantém o cômodo do original (o padrão é trocar, pra modelar sem copiar). Sem --sim só mostra o custo."""
import concurrent.futures as cf, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum
from PIL import Image, ImageDraw

argv = sys.argv[1:]
def opcao(nome, padrao=None):
    if nome not in argv: return padrao
    i = argv.index(nome); v = argv[i + 1]; del argv[i:i + 2]; return v
QUEM = opcao('--quem'); MODELO_ARG = opcao('--modelo')
args = [a for a in argv if not a.startswith('--')]
SIM = '--sim' in argv; REFINAR = '--refinar' in argv; OUTRO = '--outro-cenario' in argv
pasta = Path(args[0]); P = comum.projeto(pasta)
MODELO = MODELO_ARG or P.get('modelo_imagem', 'gpt')
pes = P.get('pessoas', {}).get(QUEM, {}) if QUEM else P.get('pessoa', {})
if QUEM and not pes: sys.exit(f'Não achei "{QUEM}" em "pessoas" no projeto.json.')
SAI = pasta / 'pessoa' / QUEM if QUEM else pasta / 'pessoa'; SAI.mkdir(parents=True, exist_ok=True)
cen = pes.get('cenario') or P.get('cenario', '')
CAMERA = pes.get('camera') or P.get('camera')
if OUTRO: escolhida, ref = Path(args[1]), Path(args[2])
else: escolhida, ref = None, Path(args[1])

# Qualidade de câmera: celular amador por padrão; "camera" no projeto (programa de TV, podcast) troca.
QUALIDADE = (f'Keep the same camera quality as the reference ({CAMERA}): same lighting, no extra polish. ' if CAMERA else
             'Keep the same amateur phone-camera quality: same blur, grain, compression and colors. No sharpening, retouching or studio polish. '
             'Imperfect indoor light from one window or room light, asymmetrical shadows, slightly mixed color temperature, natural phone depth of field, no cinematic bokeh. ')
PELE = ('Real unretouched skin everywhere (face, neck, chest, hands): pores, oily T-zone sheen, uneven tone and redness, knuckle creases. No smoothing or airbrushing. '
        'Natural imperfect hands with knuckle wrinkles and uneven fingers. Natural non-glossy lips with fine texture. '
        'No mirror symmetry: slightly different eyebrow height and mouth corners. ')
OLHO = ('IMPORTANT: the person looks DIRECTLY INTO THE CAMERA LENS with direct eye contact with the viewer, pupils centered on the lens, '
        'exactly like the person in the reference (not looking above, below or to the side of the camera). ')


def prompt_nova(desc):
    """Troca de identidade (o prompt que deu o resultado mais real nos testes)."""
    sala = (f'Keep the same background: {cen or "the same room"}. ' if P.get('manter_cenario') else
            f'Different indoor setting of the same type and mood: different furniture, wall color and decor{": " + cen if cen else ""}. ')
    return ('Use this photo as reference for pose and framing ONLY. '
            '1. MOST IMPORTANT: replace the person\'s identity with an entirely new, unrelated person: different bone structure, eye shape and color, '
            'nose, lips, eyebrows, skin tone and freckles/moles. The new person must NOT resemble the original in any recognizable way; design a new '
            'person from scratch, not a modified one. Clearly different hair color, texture and style. Slight natural facial asymmetry. '
            f'The new person: {pes.get("aparencia", "")} {desc}. '
            '2. Replace all accessories: different rings, jewelry, nail color, no similar items in the same places. '
            '3. Keep exactly the body pose, hand gesture, camera angle and framing/crop. '
            f'4. Different top: {pes.get("roupa") or "different color, texture and fit"}. '
            '5. Remove all on-screen text, captions, logos and timers. '
            f'6. {sala}' + QUALIDADE + PELE + OLHO +
            'Result: a completely different real person, photographed in the same pose and framing.')


def prompt_outro():
    return ('Image 1 is the reference for POSE, CAMERA ANGLE and FRAMING ONLY'
            f'{": " + pes["acao2"] if pes.get("acao2") else ""}. Image 2 is the PERSON: put exactly this person from image 2 (same face, same hair, '
            'same skin, same age, same clothes) into that pose and framing. Nothing of the person in image 1 remains (not the face, hair or clothes). '
            f'Setting: {pes.get("cenario2") or "the same kind of room as image 2 (her or his own home), not the room of image 1"}. '
            'Remove all text and captions. ' + QUALIDADE + PELE)


def prompt_refinar():
    return ('Same exact person as in the image, same face, same clothes, same pose, same framing and same background. '
            'Make it look even more like a real candid phone video frame. ' + QUALIDADE + PELE + OLHO)


if OUTRO: jobs = [('cena2_', k, prompt_outro()) for k in range(2)]
elif REFINAR: jobs = [('refino', k, prompt_refinar()) for k in range(2)]
else:
    descs = pes.get('opcoes') or [f'a {pes.get("genero", "woman")} around {pes.get("idade", 35)}, distinct face and hair, version {k + 1}' for k in range(3)]
    jobs = [(f'pessoa{k + 1}', k, prompt_nova(d)) for k, d in enumerate(descs[:3])]

comum.confirmar_gasto((7.7 if MODELO == 'seedream' else 7.5) * len(jobs), SIM)
urls_ref = [comum.subir(ref)] + ([comum.subir(escolhida)] if OUTRO else [])     # outro cenário: 1ª = pose, 2ª = pessoa


def gera(job):
    nome, k, p = job
    if MODELO == 'seedream': modelo, inp = 'seedream/5-5-image-to-image', {'prompt': p, 'image_urls': urls_ref, 'aspect_ratio': '9:16', 'size': '2K'}
    else: modelo, inp = 'gpt-image-2-6/flare-image-to-image', {'prompt': p, 'input_urls': urls_ref, 'aspect_ratio': '9:16', 'resolution': '1K', 'quality': 'high'}
    try:
        urls = comum.tarefa(modelo, inp)
    except RuntimeError as e:
        print(nome, 'falhou:', e); return []
    fs = []
    for i, u in enumerate(urls[:2]):
        f = SAI / (f'{nome}{k + 1}_{i}.png' if (REFINAR or OUTRO) else f'{nome}_{i}.png')
        comum.baixar(u, f); fs.append(f)
    return fs


with cf.ThreadPoolExecutor(3) as ex: arquivos = [f for fs in ex.map(gera, jobs) for f in fs]
if not arquivos: sys.exit('Nenhuma imagem saiu. Tente de novo em alguns minutos.')
# folha de comparação com o original
ims = [('ORIGINAL', Image.open(ref).convert('RGB'))] + [(f.stem, Image.open(f).convert('RGB')) for f in arquivos]
h = 640; ims = [(n, im.resize((int(im.width * h / im.height), h))) for n, im in ims]
folha = Image.new('RGB', (sum(im.width for _, im in ims), h + 40), 'black'); x = 0
for n, im in ims:
    folha.paste(im, (x, 40)); ImageDraw.Draw(folha).text((x + 8, 8), n, font=comum.fonte(24, 'Bold'), fill='yellow'); x += im.width
saida = SAI / ('refinos.jpg' if REFINAR else 'cena2.jpg' if OUTRO else 'opcoes.jpg'); folha.save(saida, quality=88)
print('\nOpções em', saida)
