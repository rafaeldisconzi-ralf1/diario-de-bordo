# Manual de Meta Ads (Facebook e Instagram)

Escrito em 08/12/2026 para o Rafael. Linguagem simples. Serve para o app (Diário de Bordo) e para a música (Canção da Estrada).
Regras do projeto continuam valendo: **nada de gasto sem o Rafael aprovar** (ver `docs/anuncios.md`).

**Como ler as marcas:**
- **[Meta]** = está na documentação oficial da Meta.
- **[Gestores]** = opinião ou experiência de gestores de tráfego (blogs, agências). Útil, mas não é regra da Meta e pode mudar.
- **[Nosso]** = conta feita com os números do nosso produto.

Contexto atual: campanha "Música - Teste Canção da Estrada - dez/26", Vendas, 1 conjunto, 8 anúncios (M01–M03 + 5 reações), R$ 20/dia,
evento de otimização **Iniciar finalização da compra**, 09/12 07:00 → 12/12 23:59, produto R$ 14,90 (sobe para R$ 24,90 em 24/12).

---

## 0. Os números do nosso produto (base de todas as contas)

| Item | Pix | Cartão |
|---|---|---|
| Preço | R$ 14,90 | R$ 14,90 |
| Taxa do Mercado Pago (~) | ~1% = R$ 0,15 | ~5% = R$ 0,75 |
| Sobra por venda (antes do custo da música com IA) | ~R$ 14,75 | ~R$ 14,15 |

- **Ponto de equilíbrio** (CPA em que o anúncio só empata, sem contar o custo de IA por música, que está em `docs/musica.md`): **~R$ 14**. Qualquer venda que custe mais que isso no anúncio dá prejuízo, **a não ser que a música venda de novo** (recompra, indicação) [Nosso].
- **CPA alvo para ter lucro de verdade:** R$ 7 a R$ 10 por venda. Honestamente: é difícil para um produto de R$ 14,90. Por isso a campanha é um **teste para aprender** (o que atrai, quem paga), não uma máquina de lucro ainda [Nosso].
- **Venda de R$ 24,90 (depois de 24/12):** sobra ~R$ 24,65 (Pix) / ~R$ 23,65 (cartão). Ponto de equilíbrio sobe para ~R$ 23. Muito mais folga.
- **Verba:** R$ 20/dia = R$ 140/semana. Em 4 dias (09–12/12) são **no máximo R$ 80** [Nosso].
- Taxas e percentuais do Mercado Pago: conferir em `docs/financas.md` antes de decidir algo grande. Os ~1% e ~5% são os que o Rafael passou, não vi na fonte oficial.

---

## 1. Estrutura da conta

### ABO x CBO (orçamento do conjunto x orçamento da campanha)
- **ABO** = você define o orçamento em cada conjunto de anúncios. **CBO** (hoje chamado "orçamento de campanha Advantage+") = você define um valor na campanha e a Meta reparte entre os conjuntos [Meta + Gestores].
- **Quando usar ABO:** teste. Quer ter certeza de que cada conjunto/público recebe dinheiro. Poucos conjuntos, verba pequena [Gestores].
- **Quando usar CBO:** escalar, com vários conjuntos que já provaram vender. A Meta joga o dinheiro no conjunto com menor custo estimado [Gestores].
- **Quando NÃO usar CBO:** pixel novo, sem histórico de compra, e vários conjuntos. A Meta tende a gastar no que é barato e não converte [Gestores].
- **Não dá para misturar** ABO e CBO na mesma campanha [Gestores].
- **Regra de bolso:** com uma verba pequena como a nossa (R$ 20/dia), **1 conjunto só**. Nesse caso, ABO e CBO dão quase a mesma coisa (o dinheiro vai todo para o único conjunto). Não vale perder tempo com isso agora.

### Orçamento por conjunto
- Regra de gestores: orçamento diário de cada conjunto ≈ **2x o CPA alvo** [Gestores]. Para nós (CPA alvo ~R$ 10) seria ~R$ 20/dia. Ou seja, **R$ 20/dia está no limite mínimo de um conjunto**; dois conjuntos já dividiriam demais.
- Fórmula para evitar "aprendizado limitado": orçamento diário ≈ CPA do evento × 50 ÷ 7 [Gestores]. Veja a conta na seção 3.

### Quantos anúncios por conjunto
- A Meta não dá um número oficial. Gestores indicam 3–5 ideias de gancho bem diferentes por conjunto para teste, e algo como 8–15 anúncios por conjunto em contas maiores [Gestores]. Nosso `docs/anuncios.md` já anotou 8–15.
- O que importa é **ser realmente diferente** (gancho, personagem, formato), não só trocar a frase. Anúncios parecidos entre si competem uns com os outros e a Meta gasta em um só [Gestores].
- **Nossos 8 anúncios** (3 imagens com música + 5 reações de gente real) são diferentes o bastante. Mais anúncios com R$ 20/dia só diluem a verba.

### Escalar: vertical e horizontal
- **Vertical** = aumentar o orçamento do que já funciona. Regra clássica: **no máximo +20% de uma vez**; a Meta cita que aumento de orçamento acima de ~20% pode reiniciar o aprendizado [Meta/Gestores]. Gestores sugerem esperar 48 h entre aumentos e só subir se o gasto já está batendo no limite e o resultado está bom [Gestores].
- **Horizontal** = criar anúncios/públicos/ângulos novos mantendo o que funciona. É o que a Meta mais premia hoje (veja seção 4).
- **Duplicar x aumentar:** aumentar orçamento é mais simples e não perde o histórico. Duplicar conjunto vira um conjunto novo (reinicia o aprendizado). Gestores usam duplicar para "testar o mesmo vencedor com orçamento maior" sem mexer no original, e usam "Usar publicação existente" para manter curtidas e comentários do anúncio [Gestores].
- **Quando NÃO escalar:** sem venda real confirmada no painel/Mercado Pago. "Iniciar finalização" barato não é venda.
- **Nossa regra:** nada de escalar antes de ter **pelo menos 3 vendas reais** com CPA abaixo do equilíbrio. Escalar = +20% (R$ 20 → R$ 24), nunca dobrar.

---

## 2. Estratégias de lance

Todas as definições abaixo estão na documentação oficial para desenvolvedores da Meta [Meta].

| Estratégia | O que faz | Quando usar | Quando NÃO usar | Risco |
|---|---|---|---|---|
| **Menor custo** (volume mais alto, o padrão) | A Meta gasta o orçamento inteiro e busca o máximo de resultados. Sem limite de custo. | Começo de tudo. Conta e pixel novos. Poucos dados. **É a nossa.** | Quando o CPA passa do que você paga e você já sabe o seu limite. | O custo por resultado sobe se a verba aumenta ou se o público esgota. |
| **Limite de custo** (cost cap) | Você diz o custo médio por resultado que quer. A Meta tenta ficar perto disso. | Já tem histórico (gestores falam em ~50 conversões) e CPA conhecido. Quer escalar sem estourar. | Pixel novo, pouco volume, meta apertada. | **Gasta menos que o orçamento ou nada.** A Meta avisa que o limite não é garantido. |
| **Limite de lance** (bid cap) | Teto do lance em cada leilão. | Quem conhece muito bem o equilíbrio e quer proteger o lucro mesmo perdendo volume. Mais manual. | Quem precisa de volume agora. | Lance baixo = **não entrega**. O lance não é o custo que aparece no relatório. |
| **ROAS mínimo** | Você define retorno mínimo (ex.: 3x). Precisa otimizar por **valor** e mandar o valor da compra. | Loja com várias faixas de preço e rastreio de valor confiável. | Só com poucos eventos de compra e uma única faixa de preço (nosso caso). | Meta de ROAS alta demais = **não gasta**. |

**Como escolher (regra de bolso):**
1. Começou? **Menor custo.** Sempre.
2. Tem ~50 compras (ou muitas) e sabe o CPA? Testa **limite de custo** em campanha **nova**, com meta no CPA que você quer (não no ponto de equilíbrio). Gestores sugerem ficar ~10–20% acima do CPA que já funciona [Gestores].
3. Limite de lance e ROAS mínimo: só para quem já escalou e sabe controlar.

**Mudar a estratégia de lance numa campanha que já roda reinicia o aprendizado** e deixa o desempenho instável por uns 3–5 dias [Meta/Gestores]. Teste em campanha nova, nunca em cima da que está rodando.

**Exemplos com os nossos números [Nosso]:**
- *Limite de custo em compra a R$ 10:* o pixel é novo e vamos ter poucas compras. A Meta provavelmente não consegue entregar nesse limite e o gasto vai a quase zero. **Não usar agora.**
- *Limite de custo em "Iniciar finalização" a R$ 6:* é possível, mas "iniciar" não é pagamento. No app, ~R$ 6 por início virou ~R$ 90–100 por venda (ver `docs/anuncios.md`, 03/12). Limite no evento errado só protege o custo do evento errado.
- *Limite de lance:* sem histórico, não sabemos qual lance funciona. Risco alto de não gastar nada.
- *ROAS mínimo:* temos um preço só (R$ 14,90, depois R$ 24,90). Sem ganho. Pular.
- **Conclusão:** nos próximos meses, **menor custo**. Quando houver 30–50 vendas, rodar teste de limite de custo no CPA de R$ 10 em campanha separada por 14 dias [Gestores].

---

## 3. Fase de aprendizado e "aprendizado limitado"

- **O que é:** nos primeiros dias o conjunto "está aprendendo" quem deve ver o anúncio. A Meta usa como referência **~50 eventos de otimização em 7 dias** para sair da fase. Abaixo disso o conjunto pode aparecer como **"Aprendizado limitado"** [Meta].
- **Aprendizado limitado não é castigo.** O anúncio continua rodando, só há menos dados para a Meta otimizar [Gestores, mas é como a Meta descreve].
- **Jon Loomer** (especialista reconhecido) diz que hoje o rótulo é mais um **guia** do que uma regra dura; em teste dele, entrar um anúncio novo em um conjunto forte não reiniciou o aprendizado. Ou seja: **não tenha medo do rótulo, julgue pelo resultado** [Gestores].
- **O que costuma reiniciar o aprendizado** (lista de gestores, baseada no que a Meta mostra): aumentar orçamento acima de ~20%; mudar lance/estratégia; mudar público, posicionamento ou **evento de otimização**; adicionar anúncio novo; pausar por 7 dias ou mais; **mudar o criativo** de um anúncio (imagem, texto, título, botão, link) [Gestores].
- **O que NÃO mexer na fase de aprendizado (nossa regra):** evento, público, posicionamentos, estratégia de lance, link do anúncio. Texto e criativo de anúncio em andamento: só se for necessário (ex.: reprovação). Esperar 2–3 dias.

### A conta do nosso caso [Nosso]
- 50 eventos por semana a R$ 20/dia (R$ 140/semana) exige custo por evento ≤ **R$ 2,80**.
- Otimizando para **Compra** (CPA ~R$ 10–15): ~9 a 14 compras por semana. **Longe de 50.** Aprendizado limitado é praticamente certo.
- Otimizando para **Iniciar finalização** (~R$ 5–7 cada, como no app): ~20–28 eventos por semana. **Melhor, mas ainda abaixo de 50.**
- Fórmula de gestores para orçamento ideal: CPA do evento × 50 ÷ 7. Para compra a R$ 12: ~R$ 86/dia. Para iniciar finalização a R$ 6: ~R$ 43/dia.

### Evento mais alto no funil (Iniciar finalização) — quando usar
- **Usar** quando o volume de compra é baixo demais para a Meta aprender e o pixel é novo. É o nosso caso, e já foi escolhido [Nosso].
- **Contra:** a Meta passa a buscar quem **clica para pagar**, e não necessariamente quem **paga**. No app isso aconteceu: início barato, venda cara.
- **Regra:** sempre julgar pela **venda real** (painel + Mercado Pago), não pelo "resultado" do Gerenciador. Se após ~R$ 40–45 de gasto houver muitos inícios e nenhuma venda, o problema está depois do clique (preço, Pix, texto) e não no anúncio.
- **Quando passar para Compra:** quando houver cerca de 20–30 compras em 2–3 semanas e verba maior (R$ 40+/dia). [Gestores]

---

## 4. Público e criativo

### Público
- **Advantage+ audience (público Advantage+):** só obedece com certeza a **localização, idade mínima, idioma e públicos excluídos**. O resto (interesses, faixa de idade, gênero, lookalike) vira **sugestão** que a Meta pode ultrapassar [Meta, segundo Jon Loomer]. Ele sugere usar com objetivo de compra/conversão.
- **Público original (com restrições):** serve para topo de funil e quando você precisa de controle duro (faixa de idade, gênero) ou remarketing específico [Gestores].
- **Para nós:** Advantage+ com **sugestões** (interesses de caminhão, 25–60, Brasil) é o que já está. Está certo.
- **Lookalike:** com poucas vendas, não há base. Só vale depois de ~100+ compradores reais (lista de e-mails/telefones dos compradores). Antes disso, ignorar [Gestores].
- **Exclusões:** quem já comprou (lista de compradores) quando houver lista; por ora, nada a excluir.
- **Localização:** Brasil todo é bom. Teste estados só depois de ter volume.
- **Idade:** idade mínima 25 já é controle duro. Dos dados do app: 65+ gastou muito, mas vendeu pouco (amostra pequena). Não fechar idade com poucos dados.

### O que a Meta mais premia hoje (2026)
- **Criativo virou o "público".** O sistema Andromeda escolhe quem vê pelo anúncio. Gestores recomendam **anúncios com ideias bem diferentes** (dor, prova, demonstração, formato), e não pequenas variações do mesmo anúncio [Gestores].
- **9:16 em vídeo** (Reels e Stories); 4:5 no feed. Vídeos curtos (15–30 s) [Gestores]. Nossos dados do app: 6 de 6 inícios vieram de Reels (amostra pequena).
- **Gancho nos 3 primeiros segundos.** Promessa clara, pergunta forte ou algo que interrompe [Gestores].
- **UGC / jeito caseiro** (gente real falando ou reagindo) tende a chamar mais atenção que arte polida [Gestores]. **Nossas 5 reações são exatamente isso.**
- **Fadiga:** gestores falam em 2–4 semanas por criativo, e sinais como **frequência acima de ~3**, **CTR caindo 10–30%** e **CPM subindo** [Gestores]. Para campanha de 4 dias, fadiga não é problema; para uma campanha longa, é.
- **Teste A/B:** teste uma coisa de cada vez (só o gancho, ou só a imagem). Cada teste em conjunto próprio por 3–5 dias [Gestores]. Com R$ 20/dia, **não dá para testar tudo**: teste por **anúncios diferentes dentro do mesmo conjunto** e olhe quem recebe a verba.
- **Advantage+ criativo / aprimoramentos:** mantemos **desligados** (regra do Rafael: não deixar a Meta mexer em música, texto ou adicionar IA). Se aparecer rótulo de conteúdo gerado por IA, marcar.

---

## 5. Métricas e diagnóstico

| Métrica | O que mede | Como ler (referência de gestores, varia muito) |
|---|---|---|
| **CPM** | custo de mil impressões | Sobe em época de alta concorrência (dezembro, Black Friday). Se sobe junto com a frequência, o público está cansado. |
| **CTR do link** | % de quem viu e clicou no link | Se estiver muito baixo (por volta de 1% ou menos), o gancho ou a imagem não chamam [Gestores]. |
| **CPC do link** | custo do clique no link | Resultado do CTR e do CPM. |
| **Custo por visualização da página (LPV)** | clique que realmente carregou a página | Se o clique é bem mais alto que a LPV, a página demora/cai ou o clique é acidental. |
| **Taxa de conexão** | LPV ÷ cliques no link | Abaixo de ~70% costuma indicar página lenta [Gestores]. |
| **Taxa de checkout** | iniciar finalização ÷ LPV | Mostra se a oferta e a página convencem. |
| **CPA** | custo por compra | Compare com o equilíbrio (~R$ 14). |
| **ROAS** | receita ÷ gasto | **ROAS de equilíbrio ≈ 1,0** (R$ 14,90 de receita ÷ R$ 14,90 gasto, antes das taxas); alvo > 1,5 (R$ 22 de receita para cada R$ 14,90 gasto, se sustentável). |
| **Frequência** | média de vezes que cada pessoa viu | Acima de ~3 em 4 dias com verba pequena indica público estreito ou cansado [Gestores]. |

### Sintoma → causa provável → o que fazer

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| Gasto zero ou muito baixo | Anúncios em análise; limite de gasto da conta; saldo; lance/limite apertado | Ver status dos anúncios, saldo, avisos de conta. Não mexer em orçamento ainda. |
| CPM muito alto | Público pequeno, concorrência, época cara | Esperar 2–3 dias; manter público aberto. |
| CTR baixo (< ~1%) | Gancho fraco, imagem que não para o dedo | Trocar o anúncio, não a campanha. Testar outro gancho/formato. |
| CTR bom, mas poucos cliques que carregam | Página lenta ou clique acidental | Testar velocidade da página no celular; conferir link e pixel. |
| Muitas visitas, poucos inícios | Página não convence, quiz longo, preço não aparece | Revisar a página (`docs/conversao.md`). |
| Muitos inícios, **0 venda** | Pix não pago, desconfiança, quiz abandonado, pagamento com erro | Testar compra real no celular; ver Pix gerado e não pago; mensagem após Pix. Foi o caso do app. |
| Frequência alta, CTR caindo | Fadiga de criativo | Entrar anúncio novo diferente (não pausar tudo de uma vez). |
| Resultado oscila um dia bom/um ruim | Normal em verba pequena | Julgar por 3 dias, não por 1. |
| Gerenciador mostra mais "resultados" que o painel mostra vendas | Atribuição, evento diferente (iniciar x compra) | Ver seção 6. Confiar no painel + Mercado Pago. |

### Quanto gastar antes de decidir
- **Regra de gestores:** gastar **2 a 3x o ticket (ou o CPA alvo)** por anúncio antes de matar [Gestores]. Para nós, ticket R$ 14,90 → **R$ 30 a R$ 45 por anúncio**. Esse valor também cabe no padrão que o Rafael já usa (pausar com R$ 50 e 0 venda).
- **Mas:** com R$ 20/dia e 8 anúncios, cada um recebe poucos reais. A Meta concentra no que acha melhor; **anúncio que não recebe verba não está "reprovado", está sem dados.**
- **Pausar:** conjunto/anúncio com R$ 45 gastos e 0 início de compra; ou R$ 50 com 0 venda real (regra antiga, mantida).
- **Escalar:** só com venda real (ver seção 8).

---

## 6. Rastreio

- **Pixel (navegador) + API de Conversões (servidor)** mandando o mesmo evento é o recomendado pela Meta: o pixel sozinho perde dados (bloqueadores, navegador); o servidor completa [Meta].
- **Deduplicação:** a Meta junta os dois eventos como um só quando o **nome do evento** e o **event_id** são iguais no pixel (`eventID`) e no servidor (`event_id`). Vale se chegam dentro de **48 horas** [Meta]. Sem event_id igual, a compra conta em dobro. Regra de bolso: **toda Compra e todo Iniciar finalização precisa do mesmo event_id nos dois lados.**
- **Qualidade de correspondência (EMQ):** nota de 0 a 10 no Gerenciador de Eventos que diz o quanto a Meta consegue ligar o evento a uma pessoa. Quanto mais dados (e-mail, telefone, nome, IP, user agent, cookies `fbp`/`fbc`), maior a nota e melhor a otimização [Meta]. Enviar o mais perto possível de tempo real [Meta]. Use **Testar eventos** para conferir.
- **Valor da compra:** mandar o valor real no evento Compra (cartão e Pix) para o relatório.
- **Atribuição:** padrão do Gerenciador é **7 dias após clique e 1 dia após visualização**. Conta também cliques que não são no link (curtir, abrir vídeo) e pode creditar compras em outro aparelho se a pessoa está logada [Meta, segundo Jon Loomer].
- **Por que o Gerenciador mostra mais (ou menos) que o painel:** (1) a Meta conta vendas "vistas" sem clique; (2) conta clique em 7 dias, e o painel conta por UTM; (3) a venda pode ter vindo por WhatsApp ou depois; (4) o evento otimizado (Iniciar finalização) não é venda; (5) o pixel pode perder gente com bloqueio. Por isso: **a verdade é Mercado Pago/painel.**
- **UTM:** cada anúncio deve ter `utm_source=meta&utm_medium=pago&utm_campaign=musica_dez&utm_content=<id>` (M01..M03; R1..R5). Conferir se as reações R1–R5 têm o `utm_content` certo, senão o painel não separa qual anúncio vendeu.

---

## 7. Políticas e saúde da conta

- **O que costuma reprovar** [Gestores, e a Meta cita em suas políticas]: promessa enganosa ("entrega em 1 h" sem ser verdade, garantia falsa), depoimento inventado, antes/depois falso, preço riscado falso, falar de características pessoais do usuário ("você que espera em casa"), imagem de pessoa real sem permissão, marca de terceiros. Já ajustamos isso nos textos (conselho do Muse, 08/12).
- **Rótulo de IA:** como mostramos pessoas e músicas feitas com IA, manter a frase "feita com IA" no texto e marcar o rótulo quando o editor pedir.
- **Preço no anúncio tem que ser verdadeiro.** "R$ 14,90 só até 24/12" é válido porque o preço realmente sobe; em 24/12 **trocar o texto** (ou o anúncio vira enganoso).
- **Aviso "Aproveite agora, verificação poderá ser necessária"** (apareceu para nós): não achei explicação oficial dele. Pelo que se vê, parece um aviso comum para contas ou formas de pagamento com pouco histórico. **Não é reprovação.** Mas se a Meta pedir verificação (documento, empresa), o Rafael faz. Se pedirem documento, é só ele que entrega. [Opinião minha, não fonte oficial.]
- **Contas novas têm limite de gasto diário** (aumenta sozinho em dias a uma semana se você paga em dia) e o **limite de cobrança** começa baixo e sobe a cada pagamento [Gestores/graphed.com]. Para nós, R$ 20/dia deve caber.
- **Forma de pagamento:** cartão estável, de preferência com cartão reserva; pagar em dia; não trocar de cartão toda hora. Saldo pré-pago zerado = "erro no pagamento" e anúncio parado.
- **Não mudar muito de uma vez:** muitas edições seguidas, reenviar anúncio reprovado sem mudar nada, ou criar conta nova após restrição aumentam o risco de a conta ser limitada [Gestores/bir.ch]. Se um anúncio for reprovado: **corrigir o motivo**, não só reenviar.
- **Segurança:** dupla verificação (2FA) no Facebook do Rafael; não dividir acesso com pessoas desconhecidas.

---

## 8. Plano prático para a NOSSA campanha (09–12/12)

Meta de aprendizado: **descobrir se alguém paga R$ 14,90 pela música**, qual gancho atrai, e onde o funil perde gente. Verba total máxima: R$ 80.

### Antes de ligar (08/12 à noite)
- [ ] Anúncios aprovados (não "em análise" nem reprovados).
- [ ] Saldo/pagamento ok (sem "erro no pagamento").
- [ ] Link com UTM em todos os 8 anúncios (`utm_content` = M01..M03, R1..R5).
- [ ] Rafael faz **uma compra de teste** pelo celular (Pix) e confere se o painel mostra a venda.
- [ ] Pixel e API enviando Iniciar finalização e Compra com o mesmo `event_id`.

### Dia 1 (qua 09/12) — só olhar, não mexer
- Aprovados? Gastando? Quanto gastou até a noite (esperado ~R$ 15–20)?
- Se **gastou 0** na manhã: ver status, saldo, aviso da conta. Não aumentar orçamento nem mudar nada.
- Qualquer venda real: registrar (anúncio, horário, Pix/cartão).
- **Não mexer** em evento, público, orçamento. Aceitar a fase de aprendizado.

### Dia 2 (qui 10/12) — leitura do primeiro sinal
- Olhar por anúncio: gasto, CPM, CTR do link, cliques → visitas → inícios → vendas (painel).
- **Regra de pausa:** anúncio com **R$ 30 de gasto e CTR do link < 0,7%** ou CPM muito acima do resto → candidato a pausar (mas ver se recebeu verba suficiente).
- Se **nenhum início de compra** com R$ 40 gastos no total: o problema é antes (gancho/página). Ler a página no celular, testar velocidade.
- **Ainda não** escalar nem pausar vários de uma vez.

### Dia 3 (sex 11/12) — decisão de poda leve
- Com ~R$ 60 gastos: ver quem concentra verba e quem tem início/venda.
- **Pausar** (no máximo 2 anúncios por vez): anúncios com R$ 30–45 gastos e 0 início de compra.
- **Manter** os que têm início de compra ou venda e CTR acima da média.
- Se **houver vendas reais** (≥ 2) com custo por venda < R$ 14: ótimo sinal, mas ainda **não escalar** (amostra muito pequena). Registrar.
- Se **muitos inícios e 0 venda** com R$ 45+: **parar de culpar o anúncio**; olhar Pix gerado e não pago, texto depois do pedido, confiança (`docs/conversao.md`).

### Dia 4 (sáb 12/12, termina 23:59) — fechar e decidir
- Fechar a conta: gasto total, inícios, **vendas reais**, custo por venda real, por anúncio.
- **Regras de decisão com números:**
  - **0 venda real com R$ 80 gastos:** parar a campanha de música, **não** recarregar até mexer no funil (oferta, página, texto) e conversar com o Rafael.
  - **1–2 vendas:** custo ~R$ 40–80 por venda. Não é lucro. Aprendizado: o que fez vender? Repetir só o gancho que vendeu, com mais 4–7 dias em R$ 20/dia.
  - **3 ou mais vendas com custo por venda ≤ R$ 14 (equilíbrio):** bom. Prorrogar com **+20%** (R$ 24/dia) e entrar 2–3 anúncios novos com o mesmo gancho vencedor (**não** reiniciar tudo).
  - **ROAS > 1,5 de verdade (venda real ÷ gasto)** em 3+ dias: escalar +20% a cada 2–3 dias.
- **24/12:** trocar texto e preço dos anúncios (R$ 24,90). O equilíbrio sobe para ~R$ 23, o que melhora muito a conta (ver seção 0).

### Quando valeria testar CBO x ABO ou limite de lance
- **CBO x ABO:** só se tivermos **2+ conjuntos** com verba de R$ 20/dia cada (R$ 40+/dia no total). Com R$ 20/dia, **não vale**.
- **Limite de custo / limite de lance:** só depois de 30–50 vendas e verba de R$ 40+/dia, em **campanha separada** por 14 dias. Hoje, **não**.
- **Evento Compra em vez de Iniciar finalização:** quando houver ~20–30 compras em 2–3 semanas e verba maior.
- **Campanha de Leads** (sugestão do Muse): só se o Rafael quiser testar outro objetivo, e em campanha nova. Não vale agora.

### As 5 regras de ouro da campanha atual
1. **Julgue por venda real** (painel + Mercado Pago), não por "Iniciar finalização".
2. **Não mexa** em evento, público, orçamento ou link nos 3 primeiros dias.
3. **Poda com calma:** só pausa anúncio com R$ 30–45 gastos sem sinal; no máximo 2 por vez.
4. **Escalar só +20%** e só com venda real e custo ≤ equilíbrio (~R$ 14).
5. **Preço e promessa verdadeiros:** "R$ 14,90 até 24/12" tem que ser trocado em 24/12; sempre dizer que é IA.

---

## Fontes (abertas em 08/12/2026)

**Documentação oficial da Meta**
- Estratégias de lance (menor custo, limite de custo, limite de lance, ROAS mínimo): https://developers.facebook.com/docs/marketing-api/bidding/overview/bid-strategy
- Deduplicação de eventos do Pixel e da API de Conversões (event_id, 48 h): https://developers.facebook.com/docs/marketing-api/conversions-api/deduplicate-pixel-and-server-events
- Boas práticas da API de Conversões (EMQ, parâmetros do cliente, envio em tempo real): https://developers.facebook.com/docs/marketing-api/conversions-api/best-practices

**Especialistas e gestores (opinião/experiência, não regra da Meta)**
- Jon Loomer, "The learning phase is just a label": https://pubcast.jonloomer.com/the-learning-phase-is-just-a-label/
- Jon Loomer, atribuição da Meta (7 dias clique / 1 dia visualização): https://pubcast.jonloomer.com/what-you-dont-know-about-meta-attribution/
- Jon Loomer, Advantage+ audience x público original: https://www.jonloomer.com/advantage-audience-vs-original-audiences/
- Lebesgue, fase de aprendizado (o que reinicia, "aprendizado limitado"): https://lebesgue.io/blog/facebook-ads-learning-phase/
- The Optimizer, cost cap x bid cap em 2026: https://theoptimizer.io/blog/meta-ads-bidding-in-2026-cost-cap-vs-bid-cap-and-when-to-use-each
- Stackmatix, estratégia de lances em 2026: https://www.stackmatix.com/blog/meta-ads-bidding-strategy
- Stackmatix, estratégia de criativo: https://www.stackmatix.com/blog/meta-ads-creative-strategy
- Segwise, ABO x CBO: https://segwise.ai/blog/abo-cbo-meta-ads-budget-strategies.md
- Segwise, Andromeda e criativos em 2026 (a empresa vende ferramenta de criativos; números dela merecem conferência): https://segwise.ai/blog/meta-andromeda-update-creative-strategy-2026
- Agrowth, ABO x CBO em 2026: https://agrowth.io/blogs/facebook-ads/abo-vs-cbo-facebook-ads
- Graphed, limites de gasto de contas novas: https://graphed.com/blog/how-to-increase-meta-ad-spend-limit
- Bir.ch, contas restritas e como evitar: https://bir.ch/blog/facebook-account-restricted-from-advertising

**Limites desta pesquisa:** não consegui abrir as páginas da Central de Ajuda da Meta para anúncios (só a documentação de desenvolvedores). Por isso o que está marcado [Gestores] vale como orientação, não como regra oficial. Os números de referência de CTR, taxa de conexão e frequência são de blogs e variam por nicho. O aviso "verificação poderá ser necessária" não tem explicação oficial que eu tenha encontrado.
