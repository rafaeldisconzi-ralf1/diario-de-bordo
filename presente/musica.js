/* Canção Pra Quem Você Ama (/presente): quiz -> espera -> prévia -> Pix/cartão, tudo numa janela por cima da mesma página.
   Estrutura copiada do Heartnote (inline.js + quiz.js), com pagamento do Mercado Pago igual ao app. */
(function () {
  'use strict';
  var API = 'https://kmaldmypdvapihsxpfmz.supabase.co/functions/v1/musica';
  var MIN_PALAVRAS = 10;
  var q = new URLSearchParams(location.search);
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var brl = function (v) { return 'R$ ' + Number(v).toFixed(2).replace('.', ','); };
  var post = function (rota, corpo) {
    return fetch(API + '/' + rota, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corpo) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.erro || 'erro'); return j; }); });
  };
  var get = function (rota, id) { return fetch(API + '/' + rota + '?id=' + encodeURIComponent(id)).then(function (r) { return r.json(); }); };
  function px(ev, extra) {
    try {
      // InitiateCheckout passa pelo painel (Pixel + API de Conversões com o mesmo event_id)
      if (ev === 'InitiateCheckout' && window.__trk && window.__trk.send) { window.__trk.send(ev, extra && extra.value); return; }
      if (window.fbq) fbq('track', ev, extra || {});
    } catch (e) {}
  }

  // ================= QUIZ =================
  var form = $('#quiz'), etapas = [].slice.call(form.querySelectorAll('.etapa'));
  var total = etapas.length, atual = 0, seguir = $('#seguir'), voltar = $('#voltar'), erro = $('#erro');
  var IDEIAS = ['Como nos conhecemos: ', 'Uma lembrança que nunca esqueço: ', 'O que mais admiro nessa pessoa: ', 'Uma mania engraçada dela: ', 'O que eu queria dizer: ', 'O lugar onde tudo aconteceu: '];
  function val(n) {
    var el = form.querySelector('[name="' + n + '"]:checked') || form.querySelector('[name="' + n + '"]:not([type=radio])');
    return el && el.value ? el.value.trim() : '';
  }
  function palavras(s) { return (String(s).match(/[A-Za-zÀ-ÿ0-9]+/g) || []).length; }
  function mostra(i, semRolar) {
    atual = i;
    etapas.forEach(function (s, k) { s.classList.toggle('on', k === i); });
    $('#passo').textContent = 'Passo ' + (i + 1) + ' de ' + total;
    $('#barra').style.width = ((i + 1) / total * 100) + '%';
    voltar.hidden = i === 0;
    seguir.textContent = i === total - 1 ? 'Fazer minha música' : 'Continuar';
    seguir.hidden = etapas[i].hasAttribute('data-auto') && !val(etapas[i].querySelector('input').name);
    erro.textContent = '';
    if (i === 5) $('#nome-titulo').textContent = val('para') === 'eu' ? 'Qual é o seu nome ou apelido?' : 'Qual o nome de quem vai receber?';
    var campo = etapas[i].querySelector('input[type=text],input[type=email],textarea');
    if (campo && !semRolar) setTimeout(function () { campo.focus({ preventScroll: true }); }, 250);
    if (!semRolar) form.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  var PRECISA = { 0: ['para', 'Escolha para quem é a música.'], 1: ['ocasiao', 'Escolha a ocasião.'], 2: ['estilo', 'Escolha um estilo.'], 3: ['voz', 'Escolha a voz.'], 4: ['clima', 'Escolha o sentimento.'], 5: ['nome', 'Escreva o nome ou apelido.'], 6: ['historia', 'Conte um pouco da história.'], 7: ['email', 'Escreva seu e-mail.'] };
  function confere(i) {
    var p = PRECISA[i];
    if (p && !val(p[0])) { erro.textContent = p[1]; return false; }
    if (i === 6 && palavras(val('historia')) < MIN_PALAVRAS) { erro.textContent = 'Conte um pouco mais: pelo menos ' + MIN_PALAVRAS + ' palavras para a música ficar do jeito que você imagina.'; return false; }
    if (i === 7) {
      var e = val('email').toLowerCase(), s = sugestaoEmail(e);
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(e)) { erro.textContent = 'Confira o e-mail. Exemplo: joao@gmail.com'; return false; }
      if (s && seguir.dataset.conf !== s) { form.email.value = s; seguir.dataset.conf = s; erro.textContent = 'Você quis dizer ' + s + '? Corrigimos. Toque de novo para seguir.'; return false; }
    }
    return true;
  }
  // corrige erros comuns no e-mail (mesma ideia do app)
  function sugestaoEmail(e) {
    var m = e.match(/^([^@\s]+)@([^@\s]+)$/); if (!m) return null;
    var u = m[1], d = m[2];
    var certos = { 'gmail.com': ['gmial.com', 'gmai.com', 'gmal.com', 'gamil.com', 'gmail.co', 'gmail.cm', 'gnail.com', 'gmaill.com', 'gmail.comm', 'gmail.con', 'gmail.om'], 'hotmail.com': ['hotmal.com', 'hotmai.com', 'hotmial.com', 'hotmail.co', 'hotmail.con', 'hotmil.com'], 'outlook.com': ['outlok.com', 'outlook.co', 'outlook.con'], 'icloud.com': ['iclod.com', 'icloud.co', 'icloud.con'] };
    for (var ok in certos) {
      if (d === ok) return null;
      if (d.indexOf(ok) === 0 && d.length > ok.length && !(d === ok + '.br')) return u + '@' + ok;
      if (certos[ok].indexOf(d) > -1) return u + '@' + ok;
    }
    return null;
  }
  // escolheu uma opção: segue sozinho
  var timer;
  form.addEventListener('change', function (e) {
    var t = e.target; if (t.type !== 'radio') return;
    var st = t.closest('.etapa'); if (!st.hasAttribute('data-auto')) return;
    clearTimeout(timer); timer = setTimeout(function () { if (atual < total - 1) mostra(atual + 1); }, 300);
  });
  voltar.addEventListener('click', function () { if (atual > 0) mostra(atual - 1); });
  seguir.addEventListener('click', function () { if (!confere(atual)) return; if (atual < total - 1) return mostra(atual + 1); enviar(); });
  form.addEventListener('keydown', function (e) { if (e.key === 'Enter' && e.target.tagName === 'INPUT') { e.preventDefault(); seguir.click(); } });
  // ideias e contador de palavras
  var ta = form.historia, caixa = $('.ideias');
  IDEIAS.forEach(function (t) {
    var b = document.createElement('button'); b.type = 'button'; b.className = 'ideia'; b.textContent = t.replace(/:? $/, '');
    b.addEventListener('click', function () { var v = ta.value; ta.value = v + (v && !/\n$/.test(v) ? '\n' : '') + t; ta.focus(); ta.setSelectionRange(ta.value.length, ta.value.length); conta(); });
    caixa.appendChild(b);
  });
  function conta() {
    var n = palavras(ta.value), ok = n >= MIN_PALAVRAS, b = $('.cbarra i'), p = $('#contador');
    b.style.width = Math.min(100, n / MIN_PALAVRAS * 100) + '%'; b.className = ok ? 'ok' : '';
    p.textContent = ok ? '✔ Ótimo! Pode seguir, ou conte mais.' : n + ' de ' + MIN_PALAVRAS + ' palavras · faltam ' + (MIN_PALAVRAS - n);
    p.style.color = ok ? 'var(--ok)' : 'var(--placa)';
  }
  ta.addEventListener('input', function () { conta(); if (palavras(ta.value) >= MIN_PALAVRAS) erro.textContent = ''; }); conta();
  // "Refazer": volta com as respostas anteriores
  if (q.get('refazer') === '1') {
    try {
      var ant = JSON.parse(localStorage.getItem('presente-quiz') || 'null');
      if (ant) Object.keys(ant).forEach(function (k) {
        form.querySelectorAll('[name="' + k + '"]').forEach(function (el) { if (el.type === 'radio') el.checked = el.value === ant[k]; else el.value = ant[k]; });
      });
      conta();
    } catch (e) {}
  }
  mostra(0, true);

  function enviar() {
    seguir.disabled = true; seguir.textContent = 'Enviando…';
    var d = { produto: 'presente' };
    ['para', 'ocasiao', 'estilo', 'voz', 'clima', 'nome', 'historia', 'email'].forEach(function (n) { d[n] = val(n); });
    d.email = d.email.toLowerCase();
    try { localStorage.setItem('presente-quiz', JSON.stringify(d)); } catch (e) {}
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'fbclid', 'gclid'].forEach(function (k) { if (q.get(k)) d[k] = q.get(k); });
    try { var t = window.__trk && window.__trk.get && window.__trk.get(); if (t) for (var k in t) if (t[k] && !d[k]) d[k] = t[k]; } catch (e) {}
    post('quiz', d).then(function (j) {
      px('Lead', { content_name: 'quiz musica' });
      comecar(j.id, d.nome);
    }).catch(function (e) {
      erro.textContent = e.message && e.message !== 'erro' ? e.message : 'Algo deu errado. Tente de novo.';
    }).then(function () { seguir.disabled = false; seguir.textContent = 'Fazer minha música'; });
  }

  // ================= JANELA (espera, prévia, pagamento) =================
  var fundo, jan, id, nome = '', pronta = false, mostrado = 0, alvo = 0, tique, pollT, tentativas = 0, audio, tocando = false, espera, preco = 0, devagar = false;
  function monta() {
    if (fundo) return;
    fundo = document.createElement('div'); fundo.className = 'janela-fundo'; fundo.hidden = true;
    fundo.innerHTML = '<div class="janela" role="dialog" aria-modal="true"><button class="x" aria-label="Fechar">×</button><div id="jcorpo"></div></div>';
    document.body.appendChild(fundo);
    jan = $('#jcorpo', fundo);
    $('.x', fundo).addEventListener('click', fecha);
  }
  function abre() { monta(); fundo.hidden = false; document.body.style.overflow = 'hidden'; var p = $('#pilula'); if (p) p.hidden = true; }
  function fecha() {
    if (!pronta && id && !confirm('Sua música está quase pronta! Fique mais um pouco para ouvir aqui mesmo. Quer fechar assim mesmo?')) return;
    fundo.hidden = true; document.body.style.overflow = ''; clearInterval(espera);
    if (audio) audio.pause();
    pilula();
  }
  function pilula() {
    if (!id) return;
    var p = $('#pilula');
    if (!p) { p = document.createElement('button'); p.id = 'pilula'; p.className = 'pilula'; document.body.appendChild(p); p.addEventListener('click', function () { abre(); if (pronta) telaPrevia(); }); }
    p.textContent = pronta ? '▶ Ouvir a música' + (nome ? ' para ' + nome : '') : '⏳ Sua música está quase pronta';
    p.hidden = false;
  }
  function telaEspera() {
    var ondas = ''; for (var i = 0; i < 16; i++) ondas += '<i style="animation-delay:-' + (i * 0.12).toFixed(2) + 's"></i>';
    jan.innerHTML = '<h2>Fazendo a música' + (nome ? ' para ' + esc(nome) : '') + '</h2><p class="fino">A sua história está virando canção.</p>' +
      '<div class="pct" id="pct">0%</div><div class="ondas">' + ondas + '</div><div class="barra"><i id="jbarra" style="width:2%"></i></div>' +
      '<div class="etapa-txt" id="etapa">Lendo a sua história…</div><p class="fino" id="nota">Leva uns 3 minutos. Fique nesta tela: a prévia começa a tocar aqui mesmo.</p>';
    clearInterval(tique);
    tique = setInterval(function () { if (mostrado < alvo) mostrado += Math.max(0.4, (alvo - mostrado) / 14); if (mostrado > alvo) mostrado = alvo; var a = $('#pct', jan); if (a) { a.textContent = Math.round(mostrado) + '%'; $('#jbarra', jan).style.width = mostrado + '%'; } }, 120);
  }
  function acompanha() {
    get('status', id).then(function (j) {
      alvo = Math.max(alvo, j.progresso || 0);
      var s = $('#etapa', jan); if (s && j.etapa) s.textContent = j.etapa;
      if (j.status === 'pronta') { alvo = 100; return setTimeout(telaPrevia, 500); }
      if (j.status === 'fila') return telaFila();
      if (j.status === 'desconhecida') { clearInterval(tique); jan.innerHTML = '<h2>Pedido não encontrado</h2><p>Confira o link do e-mail ou faça o quiz de novo.</p><a class="btn" href="./">Fazer o quiz</a>'; return; }
      if ((j.idade || 0) > 240 && !devagar) { devagar = true; var n = $('#nota', jan); if (n) n.innerHTML = '<b>Está quase!</b> Algumas músicas levam um pouco mais. Deixe esta tela aberta.'; }
      if (++tentativas > 330) return telaFila();
      pollT = setTimeout(acompanha, tentativas < 60 ? 2000 : 4000);
    }).catch(function () { pollT = setTimeout(acompanha, 4000); });
  }
  function telaFila() {
    clearInterval(tique); pronta = false;
    jan.innerHTML = '<h2>Sua música está no estúdio</h2><p>Estamos terminando os últimos detalhes. Assim que ficar pronta, mandamos o link da prévia no seu e-mail.</p><p class="fino">Olhe também a caixa de spam.</p><button class="btn" id="jok">Entendi</button>';
    $('#jok', jan).onclick = function () { fundo.hidden = true; document.body.style.overflow = ''; };
  }
  function hora(t) { t = Math.max(0, Math.floor(t)); return Math.floor(t / 60) + ':' + ('0' + (t % 60)).slice(-2); }
  function telaPrevia() {
    get('ouvir', id).then(function (j) {
      if (!j.previa) return telaFila();
      clearInterval(tique); clearTimeout(pollT); pronta = true; preco = j.preco; nome = j.nome || nome;
      if (j.pago) return telaAprovado();
      jan.innerHTML = '<h2>Prévia da música</h2><p class="fino">Para <b>' + esc(j.nome) + '</b> · ' + esc(j.titulo) + '</p>' +
        '<div class="player"><button class="tocar" id="tocar" aria-label="Tocar">▶</button><div class="g"><div class="barra" style="margin:0"><i id="pb" style="width:0"></i></div><div class="t"><span id="cur">0:00</span><span class="selo-previa">PRÉVIA 60 S</span><span>1:00</span></div></div></div>' +
        '<div class="letra">' + esc(j.trecho) + '</div>' +
        '<div class="oferta"><h3>Libere a música completa</h3><div class="preco">' + brl(j.preco) + '</div>' +
        '<ul><li>✔ Música inteira (2 a 3 minutos)</li><li>✔ Letra completa</li><li>✔ Chega no seu e-mail logo depois do pagamento</li><li>✔ Mande no WhatsApp para quem quiser</li></ul>' +
        '<button class="btn" id="pix">Pagar com Pix</button><button class="btn claro" id="cartao">Pagar com cartão</button>' +
        '<p class="fino" style="margin-top:12px">Pagamento único, sem assinatura · Seguro pelo Mercado Pago</p><div class="erro" id="perro"></div></div>' +
        '<button class="link" id="refazer">Não gostou? Refaça o quiz e faça outra versão</button>';
      audio = new Audio(); audio.preload = 'auto'; audio.src = j.previa; tocando = false;
      audio.addEventListener('timeupdate', function () { var t = audio.currentTime, pb = $('#pb', jan), cur = $('#cur', jan); if (pb) pb.style.width = Math.min(100, t / 60 * 100) + '%'; if (cur) cur.textContent = hora(t); if (t >= 60) audio.pause(); });
      audio.addEventListener('pause', function () { tocando = false; var b = $('#tocar', jan); if (b) b.textContent = '▶'; });
      audio.addEventListener('ended', function () { tocando = false; var b = $('#tocar', jan); if (b) b.textContent = '▶'; });
      audio.addEventListener('play', function () { tocando = true; var b = $('#tocar', jan); if (b) b.textContent = '❚❚'; });
      $('#tocar', jan).onclick = function () { if (tocando) audio.pause(); else { if (audio.ended || audio.currentTime >= 59) audio.currentTime = 0; audio.play().catch(function () {}); } };
      $('#pix', jan).onclick = function () { pagarPix(this); };
      $('#cartao', jan).onclick = function () { pagarCartao(this); };
      $('#refazer', jan).onclick = function () { try { localStorage.removeItem('presente-pedido'); } catch (e) {} location.href = './?refazer=1'; };
      var a = audio; setTimeout(function () { a.play().catch(function () {}); }, 400);
    }).catch(function () { setTimeout(telaPrevia, 3000); });
  }
  function pagarPix(b) {
    b.disabled = true; b.textContent = 'Gerando o Pix…'; $('#perro', jan).textContent = '';
    px('InitiateCheckout', { currency: 'BRL', value: preco });
    post('pagar', { id: id, forma: 'pix' }).then(function (d) {
      if (d.pago) return telaAprovado();
      if (audio) audio.pause();
      telaPix(d);
    }).catch(function (e) { b.disabled = false; b.textContent = 'Pagar com Pix'; $('#perro', jan).textContent = e.message && e.message !== 'erro' ? e.message : 'Não deu para gerar o Pix agora. Tente de novo.'; });
  }
  function pagarCartao(b) {
    b.disabled = true; b.textContent = 'Abrindo…'; $('#perro', jan).textContent = '';
    px('InitiateCheckout', { currency: 'BRL', value: preco });
    if (audio) audio.pause();
    post('pagar', { id: id, forma: 'cartao' }).then(function (d) {
      if (d.pago) return telaAprovado();
      location.href = d.url;
    }).catch(function () { b.disabled = false; b.textContent = 'Pagar com cartão'; $('#perro', jan).textContent = 'Não deu para abrir o cartão agora. Tente de novo ou pague com Pix.'; });
  }
  function telaPix(d) {
    jan.innerHTML = '<h2>Pague com Pix</h2><p class="preco" style="font-size:40px">' + brl(d.valor) + '</p>' +
      (d.qr_base64 ? '<div class="qr"><img alt="QR Code do Pix" src="data:image/png;base64,' + d.qr_base64 + '"></div>' : '') +
      '<button class="btn" id="copiar">Copiar código Pix</button><div class="codigo" id="codigo">' + esc(d.copia_e_cola) + '</div>' +
      '<ol class="passos"><li>Toque em <b>Copiar código Pix</b>.</li><li>Abra o app do seu banco e vá em <b>Pix copia e cola</b>.</li><li>Cole o código e pague.</li></ol>' +
      '<div class="esperando"><i></i>Esperando o pagamento…</div><p class="fino">Pode deixar esta tela aberta. Quando o Pix cair, ela muda sozinha e a música vai para o seu e-mail.</p>' +
      '<button class="link" id="volta">← Voltar para a prévia</button>';
    var cp = $('#copiar', jan);
    cp.onclick = function () {
      (navigator.clipboard ? navigator.clipboard.writeText(d.copia_e_cola) : Promise.reject()).then(function () { cp.textContent = 'Copiado! Agora cole no banco'; })
        .catch(function () { var r = document.createRange(); r.selectNodeContents($('#codigo', jan)); var s = getSelection(); s.removeAllRanges(); s.addRange(r); cp.textContent = 'Segure no código e toque em Copiar'; });
    };
    $('#volta', jan).onclick = function () { clearInterval(espera); telaPrevia(); };
    esperaPagamento(d.pagamento, 35);
  }
  function esperaPagamento(pagamento, minutos) {
    var inicio = Date.now(); clearInterval(espera);
    var checa = function () {
      if (Date.now() - inicio > minutos * 60e3) return clearInterval(espera);
      post('conferir', { id: id, pagamento: pagamento }).then(function (j) {
        if (j.status === 'approved') { clearInterval(espera); telaAprovado(true); }
        else if (j.status === 'rejected' || j.status === 'cancelled') { clearInterval(espera); var e = $('.esperando', jan); if (e) e.innerHTML = 'O pagamento não passou. Volte e tente de novo.'; }
      }).catch(function () {});
    };
    checa(); espera = setInterval(checa, 4000);
  }
  function telaAprovado(agora) {
    clearInterval(tique); clearInterval(espera); pronta = true;
    if (audio) audio.pause();
    if (agora) { try { if (!sessionStorage.getItem('musica-compra-' + id)) { sessionStorage.setItem('musica-compra-' + id, '1'); px('Purchase', { currency: 'BRL', value: preco }); } } catch (e) {} }
    jan.innerHTML = '<div class="aprovado"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M7.5 12.5l3 3 6-6.5"/></svg>' +
      '<h2>Pagamento aprovado!</h2><div class="esperando"><i></i>Preparando a sua música…</div></div>';
    var tentativas2 = 0;
    (function carrega() {
      get('ouvir', id).then(function (j) {
        if (!j.baixar) { if (++tentativas2 < 10) return setTimeout(carrega, 3000); throw new Error('sem link'); }
        nome = j.nome || nome;
        var pagina = location.origin + location.pathname + '?id=' + id;
        var zap = 'https://wa.me/?text=' + encodeURIComponent('Fiz uma música para você' + (j.nome ? ', ' + j.nome : '') + ' ❤️ Ouça aqui: ' + pagina);
        jan.innerHTML = '<div class="aprovado"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M7.5 12.5l3 3 6-6.5"/></svg>' +
          '<h2>Sua música está pronta!</h2><p class="fino">Para <b>' + esc(j.nome) + '</b> · ' + esc(j.titulo) + '</p>' +
          '<audio controls preload="none" src="' + esc(j.completa) + '" style="width:100%;margin:12px 0"></audio>' +
          '<a class="btn" href="' + esc(j.baixar) + '" download>Baixar a música</a>' +
          '<a class="btn claro" style="margin-top:14px" href="' + esc(zap) + '" target="_blank" rel="noopener">Mandar no WhatsApp</a>' +
          '<p class="fino" style="margin-top:14px">Também mandamos para o e-mail <b>' + esc(j.email || '') + '</b>. Guarde o link desta página: a música fica aqui.</p>' +
          (j.letra ? '<details style="text-align:left;margin-top:10px"><summary style="cursor:pointer;font-weight:700">Ver a letra completa</summary><div class="letra" style="max-height:none;color:var(--texto)">' + esc(j.letra) + '</div></details>' : '') +
          '</div>';
      }).catch(function () {
        jan.innerHTML = '<div class="aprovado"><h2>Pagamento aprovado!</h2><p>A música completa foi para o seu e-mail. Se não chegar, atualize esta página em alguns minutos.</p></div>';
      });
    })();
  }
  function comecar(novoId, n) {
    id = novoId; nome = n || ''; tentativas = 0; devagar = false; pronta = false; mostrado = 0; alvo = 4;
    try { localStorage.setItem('presente-pedido', JSON.stringify({ id: id, nome: nome, t: Date.now() })); } catch (e) {}
    abre(); telaEspera(); acompanha();
  }
  // Abrir pelo link do e-mail (?id=) ou voltar do cartão (?id=&pago=cartao)
  function retoma() {
    var qid = q.get('id');
    if (qid && /^[0-9a-f-]{36}$/.test(qid)) {
      id = qid; abre();
      if (q.get('pago') === 'cartao') {
        var pid = q.get('payment_id') || q.get('collection_id'), st = q.get('status') || q.get('collection_status');
        if (!pid || pid === 'null' || st === 'rejected' || st === 'null') {
          jan.innerHTML = '<h2>O cartão não passou</h2><p>Nada foi cobrado. Tente com outro cartão ou pague com Pix.</p><button class="btn" id="jok">Voltar para a prévia</button>';
          $('#jok', jan).onclick = telaPrevia; return;
        }
        jan.innerHTML = '<h2>Conferindo o pagamento</h2><div class="esperando"><i></i>Só um instante…</div><p class="fino">No cartão a aprovação às vezes leva alguns minutos. Pode deixar esta tela aberta.</p>';
        get('ouvir', id).then(function (j) { preco = j.preco || 0; nome = j.nome || ''; }).catch(function () {});
        return esperaPagamento(pid, 20);
      }
      telaEspera(); acompanha(); return;
    }
    try {
      var s = JSON.parse(localStorage.getItem('presente-pedido') || 'null');
      if (!s || !s.id || Date.now() - s.t > 24 * 3600e3) return;
      get('status', s.id).then(function (j) {
        if (j.status !== 'pronta' && j.status !== 'gerando') return;
        monta(); id = s.id; nome = s.nome || ''; pronta = j.status === 'pronta';
        if (!pronta) { alvo = j.progresso || 30; abre(); telaEspera(); acompanha(); return; }
        pilula();
      }).catch(function () {});
    } catch (e) {}
  }
  monta(); retoma();

  // ================= OFERTA (data de fim real, vem do servidor) =================
  get('oferta', '').then(function (o) {
    if (!o || !o.promo) return;
    var el = $('#oferta'), fim = Date.parse(o.ate);
    var tique2 = function () {
      var r = Math.max(0, fim - Date.now()), d = Math.floor(r / 864e5), h = Math.floor(r / 36e5) % 24, m = Math.floor(r / 6e4) % 60, s = Math.floor(r / 1e3) % 60;
      var dois = function (n) { return ('0' + n).slice(-2); };
      el.innerHTML = '🎄 ' + esc(o.nome).toUpperCase() + ': ' + brl(o.preco) + ' (depois ' + brl(o.depois) + ') · termina em <b>' + (d ? d + 'd ' : '') + dois(h) + ':' + dois(m) + ':' + dois(s) + '</b>';
      if (r <= 0) { clearInterval(t2); el.textContent = 'PRÉVIA GRÁTIS · SÓ PAGA SE GOSTAR'; }
    };
    var t2 = setInterval(tique2, 1000); tique2();
  }).catch(function () {});

  // ================= VER MEU PEDIDO =================
  try {
    var ped = JSON.parse(localStorage.getItem('presente-pedido') || 'null'), bp = $('#meu-pedido');
    if (ped && ped.id && !q.get('id')) { bp.hidden = false; bp.href = './?id=' + ped.id; }
  } catch (e) {}

  // ================= EXEMPLOS =================
  var ST = 'https://kmaldmypdvapihsxpfmz.supabase.co/storage/v1/object/public/musicas/previa/';
  // Exemplos: só músicas que o Rafael ouviu e aprovou (sem palavra mal pronunciada). Vazio = seção escondida.
  var EXEMPLOS = [
    { ic: '🎄', titulo: 'Pisei no Seu Pé, Marta', sub: 'Sertanejo romântico · Natal, para a esposa', mp3: ST + '9d4cf566-b9ef-493f-b363-a3449704bf81.mp3' },
    { ic: '🙏', titulo: 'Cada Oração, Dona Lúcia', sub: 'Gospel · Dia das Mães', mp3: ST + 'bab5eee2-b1a6-4646-9e1f-2e68013acb0a.mp3' },
    { ic: '🎣', titulo: 'Café na Garrafa', sub: 'MPB · saudade do pai', mp3: ST + 'dab1f2bc-092a-4676-b8d3-816692cdad59.mp3' },
    { ic: '🎉', titulo: 'Parceiro Rodrigo', sub: 'Pagode · aniversário de amigo', mp3: ST + '03399732-0469-4354-ac5d-af3da5ece838.mp3' },
    { ic: '☂️', titulo: 'O Guarda-Chuva do Pedro', sub: 'Pop · casamento', mp3: ST + '875511ca-4590-451b-b572-af8d93a6d3b9.mp3' }
  ];
  var exAudio = null, exAtual = null;
  if (!EXEMPLOS.length) { var sx = $('#exemplos'), bx = $('.ouvir-ex'); if (sx) sx.hidden = true; if (bx) bx.hidden = true; }
  var lista = $('#ex-lista');
  EXEMPLOS.forEach(function (e, i) {
    var d = document.createElement('div'); d.className = 'ex';
    d.innerHTML = '<div class="capa">' + e.ic + '</div><div class="info"><b>' + esc(e.titulo) + '</b><span>' + esc(e.sub) + '</span><div class="pb"><i></i></div></div><button aria-label="Tocar">▶</button>';
    var bt = d.querySelector('button');
    bt.onclick = function () {
      if (exAtual === d && exAudio && !exAudio.paused) { exAudio.pause(); return; }
      if (exAudio) { exAudio.pause(); }
      if (exAtual) { exAtual.classList.remove('tocando'); exAtual.querySelector('button').textContent = '▶'; }
      if (audio) audio.pause();
      exAudio = new Audio(e.mp3); exAtual = d; d.classList.add('tocando');
      exAudio.addEventListener('timeupdate', function () { d.querySelector('.pb i').style.width = Math.min(100, exAudio.currentTime / 60 * 100) + '%'; });
      exAudio.addEventListener('play', function () { bt.textContent = '❚❚'; });
      exAudio.addEventListener('pause', function () { bt.textContent = '▶'; });
      exAudio.play().catch(function () {});
      try { if (window.fbq) fbq('trackCustom', 'OuviuExemplo', { exemplo: i + 1 }); } catch (x) {}
    };
    lista.appendChild(d);
  });

  // ================= ATIVIDADE RECENTE (pedidos reais, sem nome) =================
  var PARA_TXT = { namorada: 'a namorada', namorado: 'o namorado', esposa: 'a esposa', marido: 'o marido', mae: 'a mãe', pai: 'o pai', filho: 'o filho', avos: 'os avós', amigo: 'um amigo', casal: 'um casal', eu: 'a própria história', outro: 'alguém especial' };
  var EST_TXT = { pop: 'pop', romantico: 'balada romântica', sertanejo: 'sertanejo', mpb: 'MPB', pagode: 'pagode', forro: 'forró', gospel: 'gospel', samba: 'samba', bossa: 'bossa nova', piseiro: 'piseiro', funk: 'funk melody', reggae: 'reggae', poprock: 'pop rock', rap: 'rap', violao: 'voz e violão' };
  fetch(API + '/recentes?produto=presente').then(function (r) { return r.json(); }).then(function (j) {
    var l = (j && j.lista) || []; if (!l.length) return;
    var box = document.createElement('div'); box.className = 'recente'; document.body.appendChild(box);
    var k = 0;
    var mostraUm = function () {
      var pl = $('#pilula'); if ((fundo && !fundo.hidden) || (pl && !pl.hidden)) return;
      var r = l[k++ % l.length], t = r.minutos < 60 ? 'há ' + r.minutos + ' min' : r.minutos < 1440 ? 'há ' + Math.round(r.minutos / 60) + ' h' : 'ontem';
      box.innerHTML = '<small>ATIVIDADE RECENTE</small>🎵 Uma música para <b>' + esc(PARA_TXT[r.para] || 'alguém especial') + '</b> (' + esc(EST_TXT[r.estilo] || 'música') + ') ficou pronta ' + t + '.';
      box.classList.add('on'); setTimeout(function () { box.classList.remove('on'); }, 6000);
    };
    setTimeout(function () { mostraUm(); setInterval(mostraUm, 25000); }, 8000);
  }).catch(function () {});
})();
