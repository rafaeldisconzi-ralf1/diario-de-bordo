# Foto realista da pessoa nova

A foto é a base de tudo: todas as cenas saem dela. Se ela tiver "cara de IA", o vídeo inteiro vai ter.

## Como o pessoa.py consegue realismo
1. **Parte de um quadro real do anúncio original** (image-to-image): pose, enquadramento, ângulo e a "cara de vídeo
   de celular" já são de verdade. Gerar a pessoa do zero (texto pra imagem) ficou artificial em todos os modelos.
2. **Troca a identidade inteira, não só o rosto**: estrutura óssea, olhos, nariz, boca, sobrancelha, tom de pele,
   pintas, cabelo (cor, textura e corte), roupa, acessórios, unhas e o cômodo. Os modelos tendem a "melhorar" a
   pessoa original em vez de trocar; o prompt insiste que é uma pessoa nova, criada do zero.
3. **Aparência do público** (`pessoa.aparencia`): pra anúncio brasileiro, peça "clearly Brazilian" com detalhes
   (região, ascendência, tom de pele). Sem isso sai gente com cara de gringa.
4. **Pede defeitos de câmera de celular**: poros, brilho na zona T, vermelhidão, dobras nos dedos, boca sem brilho,
   sobrancelhas e cantos da boca levemente diferentes, luz de janela com sombra irregular, granulado e compressão.
5. **Olhar na lente**: o GPT tende a fazer a pessoa olhar um pouco acima da câmera; o prompt pede contato visual
   direto. Confira isso em cada opção.
6. **Proíbe o que entrega a IA**: filtro de beleza, pele de plástico, luz de estúdio, bokeh de cinema, simetria
   perfeita, textos e sobreposições.

## Como avaliar as opções (olhe a folha opcoes.jpg)
Reprove se tiver qualquer um destes:
- pele lisa demais, brilhando, sem poro (o defeito mais comum);
- olhando pra cima ou pro lado da câmera em vez de olhar na lente;
- rosto, cabelo ou acessórios parecidos com os da pessoa original;
- olhos muito brilhantes ou com reflexo idêntico nos dois;
- dentes perfeitos e branquíssimos;
- cabelo "de capacete", sem fio solto;
- luz bonita demais (de estúdio) quando o original é luz de casa;
- fundo diferente do original (outra parede, objetos novos) ou embaçado demais;
- mãos com dedos a mais/a menos, colar ou roupa derretendo;
- qualquer texto, legenda ou marca.
Prefira a opção que parece "um cara/uma moça normal gravando no quarto". Na dúvida, mostre 2 e deixe a pessoa
escolher.

## Se nenhuma ficou boa
- Use outro quadro do original (de frente, rosto bem iluminado, boca fechada ou levemente aberta).
- Deixe as descrições mais simples e comuns ("homem de 35 anos, cabelo curto castanho, barba por fazer").
- Rode `--refinar` na melhor: mantém a pessoa e o cenário e deixa mais natural.
- Evite pedir "bonito/atraente": a IA exagera e fica artificial.

## Nas cenas em vídeo
- Todas as cenas saem da MESMA foto (o rosto e a roupa ficam iguais).
- O prompt trava o cenário ("o fundo nunca muda") e pede câmera de celular na mão, gestos naturais e pele real.
- O montar.py coloca um granulado leve por cima, que tira o "liso" do vídeo de IA.
