(() => {
  'use strict';
  const D = window.CACAO, M = window.CACAO_3D || {}, V = '?v=4'; /* raise V when the pictures change */
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const T = {
    fr: {
      dragme: 'Glissez pour tourner', seeTable: 'Voir sur ma table', see3d: 'Voir en 3D', menus: 'Les menus', loading: 'Le plat arrive…',
      add: 'Ajouter à ma liste', added: 'Dans ma liste', myList: 'Ma liste', total: 'Total', clear: 'Vider la liste',
      show: 'Montrez cet écran au serveur.', showT: 'Table {t}. Montrez cet écran au serveur.',
      arTitle: 'Posez le plat sur votre table', ar1: 'Visez la table avec le téléphone.', ar2: 'Bougez doucement de gauche à droite.', ar3: 'Le plat apparaît. Approchez-vous pour le voir de près.',
      openCam: 'Ouvrir la caméra', notNow: 'Plus tard', ok: 'D’accord', find: 'Bougez doucement le téléphone au-dessus de la table', placed: 'Glissez pour déplacer, pincez pour agrandir',
      noT: 'La caméra 3D marche sur téléphone', noP: 'Scannez ce code avec votre téléphone pour poser le plat sur votre table.',
      noPhoneT: 'Ce téléphone n’a pas la caméra 3D', noPhoneP: 'Le plat reste visible en 3D ici : tournez-le avec le doigt, écartez deux doigts pour l’agrandir.',
      allergy: 'Une allergie ? Dites-le au serveur avant de commander.', open: 'Ouvert de 7h30 à 20h00. En face du nouveau lycée, Bordj Bou Arréridj.',
      bigger: 'Agrandir le texte', back: 'Fermer', prevDish: 'Plat précédent', nextDish: 'Plat suivant', plus: 'Ajouter', minus: 'Enlever', off: 'Épuisé', cur: 'DA'
    },
    ar: {
      dragme: 'اسحب للتدوير', seeTable: 'شاهده على طاولتي', see3d: 'شاهد 3D', menus: 'القوائم', loading: 'الطبق قادم…',
      add: 'أضف إلى قائمتي', added: 'في قائمتي', myList: 'قائمتي', total: 'المجموع', clear: 'إفراغ القائمة',
      show: 'أظهر هذه الشاشة للنادل.', showT: 'طاولة {t}. أظهر هذه الشاشة للنادل.',
      arTitle: 'ضع الطبق على طاولتك', ar1: 'وجّه الهاتف نحو الطاولة.', ar2: 'حرّكه ببطء يمينا ويسارا.', ar3: 'يظهر الطبق. اقترب لتراه جيدا.',
      openCam: 'افتح الكاميرا', notNow: 'لاحقا', ok: 'حسنا', find: 'حرّك الهاتف ببطء فوق الطاولة', placed: 'اسحب للتحريك، وباعد إصبعيك للتكبير',
      noT: 'كاميرا 3D تعمل على الهاتف', noP: 'امسح هذا الرمز بهاتفك لوضع الطبق على طاولتك.',
      noPhoneT: 'هذا الهاتف لا يدعم كاميرا 3D', noPhoneP: 'يمكنك رؤية الطبق هنا: دوّره بإصبعك وباعد إصبعيك للتكبير.',
      allergy: 'عندك حساسية؟ أخبر النادل قبل الطلب.', open: 'مفتوح من 7:30 إلى 20:00. مقابل الثانوية الجديدة، برج بوعريريج.',
      bigger: 'تكبير الخط', back: 'إغلاق', prevDish: 'الطبق السابق', nextDish: 'الطبق التالي', plus: 'أضف', minus: 'أنقص', off: 'نفد', cur: 'دج'
    },
    en: {
      dragme: 'Drag to turn', seeTable: 'See it on my table', see3d: 'See in 3D', menus: 'Menus', loading: 'Your dish is coming…',
      add: 'Add to my list', added: 'On my list', myList: 'My list', total: 'Total', clear: 'Clear the list',
      show: 'Show this screen to your waiter.', showT: 'Table {t}. Show this screen to your waiter.',
      arTitle: 'Place the dish on your table', ar1: 'Point your phone at the table.', ar2: 'Move it slowly from left to right.', ar3: 'The dish appears. Lean in for a closer look.',
      openCam: 'Open the camera', notNow: 'Later', ok: 'OK', find: 'Move your phone slowly above the table', placed: 'Drag to move, pinch to enlarge',
      noT: 'The 3D camera works on phones', noP: 'Scan this code with your phone to place the dish on your table.',
      noPhoneT: 'This phone has no 3D camera', noPhoneP: 'You can still see the dish in 3D here: turn it with your finger, spread two fingers to zoom.',
      allergy: 'Any allergies? Tell your waiter before ordering.', open: 'Open from 7:30 to 20:00. Opposite the new high school, Bordj Bou Arréridj.',
      bigger: 'Larger text', back: 'Close', prevDish: 'Previous dish', nextDish: 'Next dish', plus: 'Add', minus: 'Remove', off: 'Sold out', cur: 'DA'
    }
  };
  const IDX = { fr: 0, ar: 1, en: 2 };

  /* ---- memory (private browsing must not break the menu) ---- */
  const mem = { get(k) { try { return JSON.parse(localStorage.getItem('cacao.' + k)); } catch { return null; } }, set(k, v) { try { localStorage.setItem('cacao.' + k, JSON.stringify(v)); } catch { } } };
  const table = (new URLSearchParams(location.search).get('t') || '').replace(/\D/g, '').slice(0, 3);
  const guess = (navigator.language || 'fr').slice(0, 2);
  let lang = mem.get('lang') || (guess === 'ar' ? 'ar' : guess === 'en' ? 'en' : 'fr');
  let t = T[lang];
  /* a list older than four hours belongs to a previous visit */
  const saved = mem.get('list'); let list = saved && Date.now() - saved.at < 144e5 ? saved.q : {};

  /* ---- flat index ---- */
  const items = []; D.sections.forEach(s => s.groups.forEach(g => g.items.forEach(i => { i.key = s.id + '/' + (g.t[0] || '') + '/' + i.n; i.sec = s.id; i.has = !!(i.m && M[i.m]); items.push(i); })));
  const byKey = Object.fromEntries(items.map(i => [i.key, i])), shown = items.filter(i => i.has && !i.off);
  list = Object.fromEntries(Object.entries(list).filter(([k]) => byKey[k] && !byKey[k].off));
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const name = i => lang === 'ar' ? i.ar : i.n, desc = i => i.d ? i.d[IDX[lang]] : '';
  const money = p => `${String(p).replace(/(\d)(?=(\d{3})+$)/g, '$1\u202f')}\u00a0${t.cur}`;
  const ic = n => `<svg class="ic" aria-hidden="true"><use href="#i-${n}"/></svg>`;

  /* ---- pre-rendered turns: one sheet of stills per dish, so the list spins on any phone ---- */
  const turner = (el, id) => {
    const m = M[id]; if (!m) return; const s = { f: m.f, c: m.c, u: `3d/${id}.webp${V}` };
    el.style.backgroundSize = `${s.c * 100}% ${Math.ceil(s.f / s.c) * 100}%`; el._s = s; el._set = k => {
      k = Math.round(k); k = Math.max(0, Math.min(s.f - 1, k)); if (k === el._k) return; el._k = k;
      const rows = Math.ceil(s.f / s.c); el.style.backgroundPosition = `${(k % s.c) / (s.c - 1) * 100}% ${rows > 1 ? Math.floor(k / s.c) / (rows - 1) * 100 : 0}%`;
    }; el._set((s.f - 1) / 2); return s;
  };
  /* one light studio frame first, so every dish shows at once on a weak signal; the turning sheet follows behind it */
  const net = navigator.connection || {}, slow = () => !!net.saveData || /2g|3g/.test(net.effectiveType || ''), have = new Set();
  function paint(el, id, sheet = true) {
    const s = el._s; if (!s) return; const put = () => { have.add(s.u); el.style.backgroundImage = `url(${s.u})`; el.innerHTML = ''; };
    if (have.has(s.u)) return put(); const b = M[id].v, load = () => { if (!sheet) return; const g = new Image(); g.onload = put; g.fetchPriority = 'low'; g.src = s.u; }; if (!b) return load();
    const im = new Image(); im.alt = ''; im.className = 'first'; im.draggable = false; im.fetchPriority = !sheet && el.parentNode.id === 'holder' ? 'high' : 'auto'; [im.style.left, im.style.top, im.style.width, im.style.height] = b.slice(1).map(x => x * 100 + '%'); im.onload = im.onerror = load; el.replaceChildren(im); im.src = `3d/f/${id}/00.webp${V}`;
  }
  const near = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { paint(e.target, e.target.dataset.spin, !slow()); near.unobserve(e.target); } }), { rootMargin: '900px 0px' });
  const live = new Set(), see = new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? live.add(e.target) : live.delete(e.target)), { rootMargin: '60px 0px' });
  let tick = 0; const turnAll = () => { tick = 0; const H = innerHeight; live.forEach(el => { const r = el.getBoundingClientRect(); el._set((1 - Math.max(0, Math.min(1, (r.top + r.height / 2) / H))) * (el._s.f - 1)); }); };
  if (!calm) addEventListener('scroll', () => { tick ||= requestAnimationFrame(turnAll); }, { passive: true });

  /* ---- render ---- */
  const addBtn = i => { const q = list[i.key]; return `<button class="add" type="button" data-add="${esc(i.key)}" aria-label="${esc(t.plus + ' : ' + name(i))}">${q ? `<span class="has">${q}</span>` : ic('plus')}</button>`; };
  const TAB = `<svg viewBox="0 0 200 70" preserveAspectRatio="none" aria-hidden="true"><path d="M18 12C40-2 66 8 96 5s62-9 84 4c20 12 22 34 12 47-12 14-40 8-66 9s-58 8-88 2C12 62-2 50 3 33 5 24 9 17 18 12Z"/></svg>`;

  let tab = D.sections[0].id;
  function render() {
    t = T[lang]; const R = document.documentElement; R.lang = lang; R.dir = lang === 'ar' ? 'rtl' : 'ltr';
    $$('[data-t]').forEach(e => e.textContent = t[e.dataset.t]); $$('[data-i]').forEach(e => e.setAttribute('aria-label', t[e.dataset.i]));
    $$('[data-lang]').forEach(b => b.setAttribute('aria-pressed', b.dataset.lang === lang));
    $('#tabs').innerHTML = D.sections.map(s => `<button type="button" role="tab" id="tab-${s.id}" data-tab="${s.id}" aria-controls="menu" aria-selected="${s.id === tab}" tabindex="${s.id === tab ? 0 : -1}">${TAB}${esc(s.t[IDX[lang]])}</button>`).join(''); drawMenu(); $('#insta').href = D.instagram; bag();
  }

  /* ---- one menu at a time: the guest picks a tab to see the next one ---- */
  function drawMenu() {
    $('#menu').setAttribute('aria-labelledby', 'tab-' + tab); $('#menu').innerHTML = D.sections.filter(s => s.id === tab).map(s => `<section class="sec" id="${s.id}" data-sec="${s.id}"><h1>${esc(s.t[IDX[lang]])}</h1>` +
      (s.groups.length > 1 ? `<div class="chips">${s.groups.map((g, k) => `<a href="#${s.id}-${k}">${esc(g.t[IDX[lang]])}</a>`).join('')}</div>` : '') +
      s.groups.map((g, k) => {
        const plates = g.items.filter(i => i.has), rows = g.items.filter(i => !i.has);
        return `<div class="grp" id="${s.id}-${k}">` + (g.t[0] ? `<header><h3>${esc(g.t[IDX[lang]])}</h3>${g.note ? `<p>${esc(g.note[IDX[lang]])}</p>` : ''}</header>` : '') +
          (g.art && M[g.art] ? `<div class="art" aria-hidden="true"><div class="spin" data-spin="${g.art}"></div></div>` : '') +
          (plates.length ? `<div class="plates">${plates.map(i => `<button class="plate${i.off ? ' off' : ''}" type="button" ${i.off ? 'disabled' : ''} data-open="${esc(i.key)}"><span class="pic"><span class="spin" data-spin="${i.m}"></span><span class="tag">${i.off ? t.off : ic('turn') + t.see3d}</span></span><span class="txt"><span><span class="nm">${esc(name(i))}</span>${desc(i) ? `<span class="ds">${esc(desc(i))}</span>` : ''}</span><span class="pr">${money(i.p)}</span></span></button>`).join('')}</div>` : '') +
          (rows.length ? `<ul class="rows">${rows.map(i => `<li class="row${i.off ? ' off' : ''}"><div><span class="nm">${esc(name(i))}</span>${desc(i) ? `<span class="ds">${esc(desc(i))}</span>` : ''}</div><span class="pr">${i.off ? t.off : money(i.p)}</span>${i.off ? '' : addBtn(i)}</li>`).join('')}</ul>` : '') + `</div>`;
      }).join('') + `</section>`).join('');
    live.clear(); $$('#menu [data-spin]').forEach(e => { turner(e, e.dataset.spin); near.observe(e); see.observe(e); });
    requestAnimationFrame(turnAll);
  }
  function pick(id, focus) {
    if (id !== tab) { tab = id; $$('[data-tab]').forEach(b => { const on = b.dataset.tab === tab; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1; }); drawMenu(); if (!calm) $('#menu').animate([{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'none' }], { duration: 260, easing: 'cubic-bezier(.2,.8,.25,1)' }); }
    scrollTo(0, 0); if (focus) $('#tab-' + tab).focus();
  }
  $('#tabs').onkeydown = e => { const n = D.sections.length, k = D.sections.findIndex(s => s.id === tab), d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!d) return; e.preventDefault(); pick(D.sections[(k + (lang === 'ar' ? -d : d) + n) % n].id, true); };

  document.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'); if (!a) return; e.preventDefault(); const id = a.getAttribute('href').slice(1), el = document.getElementById(id); if (!el) return; const y = id === 'haut' ? 0 : el.getBoundingClientRect().top + scrollY - 118; scrollTo({ top: y, behavior: calm || Math.abs(y - scrollY) > innerHeight * 4 ? 'auto' : 'smooth' }); });

  /* ---- my list ---- */
  const count = () => Object.values(list).reduce((a, b) => a + b, 0), sum = () => Object.entries(list).reduce((a, [k, q]) => a + byKey[k].p * q, 0);
  function put(k, n) { const q = (list[k] || 0) + n; if (q > 0) list[k] = q; else delete list[k]; mem.set('list', { at: Date.now(), q: list }); bag(); $$('[data-add]').forEach(b => { if (b.dataset.add === k) b.innerHTML = list[k] ? `<span class="has">${list[k]}</span>` : ic('plus'); }); $('#say').textContent = `${name(byKey[k])} : ${list[k] || 0}`; }
  function bag() {
    const n = count(), b = $('#bag'); b.hidden = !n; $('#bag-n').textContent = n; $('#bag-total').textContent = money(sum());
    $('#list-show').textContent = table ? t.showT.replace('{t}', table) : t.show; $('#list-total').textContent = money(sum());
    $('#list-items').innerHTML = Object.entries(list).map(([k, q]) => `<li><b>${esc(name(byKey[k]))}</b><span class="p">${money(byKey[k].p * q)}</span><span class="qty"><button type="button" data-q="-1" data-k="${esc(k)}" aria-label="${t.minus}">${ic('minus')}</button><span>${q}</span><button type="button" data-q="1" data-k="${esc(k)}" aria-label="${t.plus}">${ic('plus')}</button></span></li>`).join('');
    if (!n && $('#list').open) shut($('#list')); if (now) addState();
  }

  /* ---- dialogs: the phone's Back button closes them, one at a time ---- */
  const stack = [];
  const show = d => { if (d.open) return; d.showModal(); stack.push(d); history.pushState({ d: stack.length }, ''); };
  const shut = d => { if (d.open) history.back(); };
  addEventListener('popstate', () => { const d = stack.pop(); if (!d) return; d.close(); if (d.id === 'dish') leave(); });
  $$('dialog').forEach(d => { d.addEventListener('cancel', e => { e.preventDefault(); shut(d); }); d.addEventListener('click', e => { if (e.target.closest('[data-close]') || (e.target === d && d.classList.contains('sheet'))) shut(d); }); });

  /* ---- one dish ---- */
  let now = null, mv = null, lib = null, want = false;
  const loadLib = () => lib ||= new Promise((ok, no) => { const s = document.createElement('script'); s.type = 'module'; s.src = 'vendor/model-viewer.min.js'; s.onload = () => customElements.whenDefined('model-viewer').then(ok); s.onerror = () => { lib = null; no(); }; document.head.append(s); });
  /* compact models on screen; the full file only where Google's AR viewer will open it (Android without WebXR) */
  const full = !/android/i.test(navigator.userAgent) ? Promise.resolve(false) : navigator.xr ? navigator.xr.isSessionSupported('immersive-ar').then(v => !v, () => true) : Promise.resolve(true);
  const addState = () => { const b = $('#add'), q = list[now.key]; b.classList.toggle('done', !!q); b.innerHTML = q ? `${ic('check')}<span>${t.added} (${q})</span>` : `${ic('plus')}<span>${t.add}</span>`; };

  function openDish(k) { now = byKey[k]; fill(); show($('#dish')); }
  function fill() {
    const i = now; $('#dish').dataset.sec = i.sec; $('#dish-name').textContent = name(i); $('#dish-price').textContent = money(i.p); $('#dish-desc').textContent = desc(i); addState();
    const H = $('#holder'); H.innerHTML = '<div class="spin"></div>'; const sp = H.firstChild, s = turner(sp, i.m), seen = have.has(s.u) || !M[i.m].v; paint(sp, i.m, seen); mv = null;
    const [, bx, , bw] = M[i.m].v || [0, 0, 0, 1]; H.style.setProperty('--k', Math.max(1, Math.min(1.28, .47 / Math.max(.5 - bx, bx + bw - .5))).toFixed(3)); /* a tall glass may use more of the screen */
    $('#load').hidden = false; $('#bar').style.width = '4%'; $('#dish-hint').classList.add('off');
    /* the list picture turns under the finger until the full turn is ready, which then starts at the same angle */
    sp.onpointerdown = e => { const x = e.clientX, k = sp._k; sp.setPointerCapture(e.pointerId); sp.onpointermove = v => sp._set(k + (v.clientX - x) / sp.clientWidth * 34); sp.onpointerup = sp.onpointercancel = () => { sp.onpointermove = null; }; };
    if (!M[i.m].v) { $('#load').hidden = true; $('#dish-hint').classList.remove('off'); return; }
    const c = navigator.connection; turntable(H, i, sp, seen ? 12 : 1).then(() => { if (now === i && phone() && !(c && c.saveData)) arm(i); });
  }

  /* ---- the dish, photographed all the way round: 60 studio frames, the first dozen at once, the rest behind them ---- */
  function turntable(H, i, sp, first) {
    const [n, bx, by, bw, bh] = M[i.m].v, cv = document.createElement('canvas'), g = cv.getContext('2d'), pics = Array(n), ok = new Set(), fingers = new Map();
    let pos = 0, v = 0, raf = 0, zoom = 1, ox = 0, oy = 0, drawn = -1, touched = false, pinch = null, last = 0;
    cv.className = 'spin turn'; cv.tabIndex = 0; cv.setAttribute('role', 'img'); cv.setAttribute('aria-label', name(i));
    const draw = force => {
      let k = ((Math.round(pos) % n) + n) % n; if (!ok.has(k)) { let b = 1e9, q = k; ok.forEach(o => { const d = Math.min(Math.abs(o - k), n - Math.abs(o - k)); if (d < b) { b = d; q = o; } }); k = q; }
      if (k === drawn && !force) return; drawn = k; const S = cv.width; g.clearRect(0, 0, S, S); g.imageSmoothingQuality = 'high'; g.drawImage(pics[k], bx * S, by * S, bw * S, bh * S);
    };
    const fit = () => { const s = Math.round(cv.clientWidth * Math.min(devicePixelRatio || 1, 2.5)); if (s && s !== cv.width) { cv.width = cv.height = s; if (ok.size) draw(true); } };
    const place = () => { const m = cv.clientWidth * (zoom - 1) / 2; ox = Math.max(-m, Math.min(m, ox)); oy = Math.max(-m, Math.min(m, oy)); cv.style.transform = zoom > 1 ? `translate(${ox}px,${oy}px) scale(${zoom})` : ''; };
    const glide = () => { v *= .94; pos += v; draw(); raf = Math.abs(v) > .03 && now === i ? requestAnimationFrame(glide) : 0; };
    const touch = () => { touched = true; cancelAnimationFrame(raf); raf = 0; };
    const two = () => { const [a, b] = [...fingers.values()]; return { d: Math.hypot(a.x - b.x, a.y - b.y), x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }; };
    cv.onpointerdown = e => { touch(); v = 0; cv.setPointerCapture(e.pointerId); fingers.set(e.pointerId, { x: e.clientX, y: e.clientY }); pinch = fingers.size === 2 ? { ...two(), z: zoom, ox, oy } : null; };
    cv.onpointermove = e => {
      const f = fingers.get(e.pointerId); if (!f) return; const dx = e.clientX - f.x, dy = e.clientY - f.y; f.x = e.clientX; f.y = e.clientY;
      if (pinch && fingers.size === 2) { const q = two(); zoom = Math.max(1, Math.min(2.6, pinch.z * q.d / pinch.d)); ox = pinch.ox + q.x - pinch.x; oy = pinch.oy + q.y - pinch.y; place(); return; }
      if (fingers.size > 1) return; v = dx / cv.clientWidth * n * .6; pos += v; last = e.timeStamp; if (zoom > 1) { oy += dy; place(); } draw(); if (Math.abs(dx) > 1) $('#dish-hint').classList.add('off');
    };
    cv.onpointerup = cv.onpointercancel = e => { fingers.delete(e.pointerId); pinch = null; if (!fingers.size && !calm && e.timeStamp - last < 60) glide(); };
    cv.ondblclick = () => { zoom = zoom > 1 ? 1 : 1.9; ox = oy = 0; place(); };
    cv.addEventListener('wheel', e => { e.preventDefault(); zoom = Math.max(1, Math.min(2.6, zoom * Math.exp(-e.deltaY / 500))); place(); }, { passive: false });
    cv.onkeydown = e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { touch(); pos += d; draw(); e.preventDefault(); } };
    /* every fifth frame first, so it can turn at once; then fill the gaps */
    const order = [0, 5, 55, 10, 50, 30, 15, 45, 20, 40, 25, 35]; for (let k = 0; k < n; k++) if (!order.includes(k)) order.push(k);
    const enter = () => { if (touched || calm || now !== i) return; const t0 = performance.now(), from = pos; const go = t => { if (touched || now !== i) return; const k = Math.min(1, (t - t0) / 2600), e = k < .5 ? 4 * k ** 3 : 1 - (2 - 2 * k) ** 3 / 2; pos = from + n * e; draw(); if (k < 1) raf = requestAnimationFrame(go); else pos = from; }; raf = requestAnimationFrame(go); };
    return new Promise(done => {
      let at = 0, got = 0;
      const ready = () => { H.append(cv); fit(); new ResizeObserver(fit).observe(cv); pos = sp._k - 10; draw(true); sp.remove(); }, full12 = () => { if (want) return; $('#load').hidden = true; $('#dish-hint').classList.remove('off'); };
      const next = () => {
        if (at >= n || now !== i) return; const k = order[at++], im = new Image(); im.decoding = 'async'; im.fetchPriority = 'high';
        const end = good => { if (now !== i) return; got++; if (good) { pics[k] = im; ok.add(k); } if (got <= 12) $('#bar').style.width = got / 12 * 100 + '%'; if (got === first || (got > first && !cv.isConnected)) { if (ok.size) ready(); } else if (cv.isConnected && !raf) draw(); if (got === 12) full12(); if (got === 1 && first === 1) for (let k = 0; k < 7; k++) next(); if (got === n) { enter(); done(); } next(); };
        im.onload = () => end(true); im.onerror = () => end(false); im.src = `3d/f/${i.m}/${String(k).padStart(2, '0')}.webp${V}`;
      };
      for (let k = 0; k < (first === 1 ? 1 : 8); k++) next();       /* the first picture gets the whole line to itself */
    });
  }

  /* ---- the model for the phone's camera: fetched quietly once the dish can already be turned ---- */
  function arm(i) {
    if (mv || now !== i) return; const H = $('#holder');
    mv = document.createElement('model-viewer'); const m = mv;
    Promise.all([full, loadLib()]).then(([big]) => {
      if (now !== i || mv !== m) return; const A = { src: `3d/${i.m}${big ? '' : '-l'}.glb${V}`, alt: name(i), loading: 'eager', 'interaction-prompt': 'none', 'shadow-intensity': i.sec === 'boissons' ? '.28' : '.6', 'shadow-softness': '1', 'tone-mapping': 'neutral', exposure: '1', ar: '', 'ar-modes': 'webxr scene-viewer quick-look', 'ar-scale': 'auto', 'ar-placement': 'floor', 'xr-environment': '', 'aria-hidden': 'true', tabindex: '-1' };
      if (M[i.m].usdz) A['ios-src'] = `3d/${i.m}.usdz`;
      for (const a in A) m.setAttribute(a, A[a]);
      m.innerHTML = `<span slot="ar-button" hidden></span><div slot="progress-bar" hidden></div><div class="arui find">${t.find}</div><div class="arui placed">${t.placed}</div>`;
      m.addEventListener('progress', e => { if (want) $('#bar').style.width = Math.max(4, e.detail.totalProgress * 100) + '%'; });
      m.addEventListener('load', () => { if (now !== i || !want) return; want = false; $('#load').hidden = true; m.canActivateAR ? guide() : noAR(); });
      m.addEventListener('error', () => { if (want) { want = false; $('#load').hidden = true; noAR(); } });
      m.addEventListener('ar-status', e => { if (e.detail.status === 'failed') noAR(); });
      H.append(m);
    }).catch(() => { mv = null; if (want) { want = false; $('#load').hidden = true; noAR(); } });
  }
  function leave() { now = null; mv = null; want = false; $('#holder').innerHTML = ''; }
  const step = n => { const L = shown.filter(i => i.sec === now.sec), k = L.indexOf(now); now = L[(k + n + L.length) % L.length]; want = false; fill(); };
  $('#prev').onclick = () => step(-1); $('#next').onclick = () => step(1); $('#add').onclick = () => put(now.key, 1);

  /* ---- on the table ---- */
  const phone = () => matchMedia('(pointer: coarse)').matches;
  function askAR() {
    if (!phone()) return noAR();
    if (!mv || !mv.loaded) { want = true; $('#load').hidden = false; $('#bar').style.width = '4%'; $('#dish-hint').classList.add('off'); arm(now); return; }
    if (!mv.canActivateAR) return noAR();
    mem.get('seenAR') ? mv.activateAR() : guide();
  }
  /* a short how-to; its button is also the fresh tap that phones ask for before they open the camera */
  const guide = () => { const d = $('.d-dish'); d.style.backgroundImage = `url(3d/${now.m}.webp${V})`; d._k = -1; turner(d, now.m); show($('#guide')); };
  $('#ar').onclick = askAR;
  $('#cam').onclick = () => { mem.set('seenAR', 1); mv.activateAR(); shut($('#guide')); };
  function noAR() {
    const p = phone(); $('#noar-t').textContent = p ? t.noPhoneT : t.noT; $('#noar-p').textContent = p ? t.noPhoneP : t.noP; const q = $('#noar-qr'); q.innerHTML = '';
    if (!p) { const s = document.createElement('script'); s.src = 'vendor/qrcode.js'; s.onload = () => { const c = qrcode(0, 'M'); c.addData(location.href.split('#')[0]); c.make(); q.innerHTML = c.createSvgTag({ scalable: true, margin: 2 }).replace(/black/g, '#47200f'); }; document.head.append(s); }
    show($('#noar'));
  }

  /* ---- taps ---- */
  document.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.tab) pick(b.dataset.tab); else if (b.dataset.open) openDish(b.dataset.open); else if (b.dataset.add) put(b.dataset.add, 1); else if (b.dataset.q) put(b.dataset.k, +b.dataset.q);
    else if (b.dataset.lang) { const y = document.elementFromPoint(innerWidth / 2, 200)?.closest('.grp')?.id; lang = b.dataset.lang; mem.set('lang', lang); render(); if (y && scrollY > 240) scrollTo(0, document.getElementById(y).getBoundingClientRect().top + scrollY - 118); }
  });
  $('#bag').onclick = () => show($('#list')); $('#clear').onclick = () => { Object.keys(list).forEach(k => put(k, -list[k])); };
  const big = on => { document.documentElement.classList.toggle('big', on); $('#size').setAttribute('aria-pressed', on); }; big(!!mem.get('big')); $('#size').onclick = () => { const on = !document.documentElement.classList.contains('big'); mem.set('big', on); big(on); };

  render();
  /* the other menus' first pictures come in quietly, so a new tab is never empty */
  addEventListener('load', () => setTimeout(() => { if (!slow()) shown.filter(i => i.sec !== tab && M[i.m].v).forEach(i => { const g = new Image(); g.fetchPriority = 'low'; g.src = `3d/f/${i.m}/00.webp${V}`; }); }, 4500));
  /* warm the 3D viewer once the page is calm, unless the phone asks to save data */
  if (!(navigator.connection && navigator.connection.saveData)) addEventListener('load', () => setTimeout(() => phone() && loadLib().catch(() => { }), 4000));
})();
