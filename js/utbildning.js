// Spelare för klickbara utbildningar i utbildningsläget (css/utbildning.css).
// Utbildningens innehåll ligger som JSON i sidan: <script type="application/json" id="ut-data">.
// Skärmbilderna hämtas från mappen i data-img-base på #ut-app.
// Varje steg har antingen ett mål ("target": klicka rätt för att gå vidare)
// eller numrerade ytor ("spots": klicka för att läsa vad som syns).
// Instruktionen visas i en pratbubbla (#ut-callout) som placeras vid ytan.
(function () {
    'use strict';
    const app = document.getElementById('ut-app');
    const dataEl = document.getElementById('ut-data');
    if (!app || !dataEl) return;

    const DATA = JSON.parse(dataEl.textContent);
    const W = DATA.width, H = DATA.height, S = DATA.steps, CH = DATA.chapters, N = S.length;
    const base = app.dataset.imgBase || '';
    // Bildernas proportioner styr skärmbildsytan (css/utbildning.css)
    app.style.setProperty('--ut-ratio', W / H);
    const $ = id => document.getElementById(id);
    let i = -1, zoom = false, active = -1;
    const seen = S.map(() => new Set()), doneStep = S.map(() => false);
    const firstOf = c => S.findIndex(s => s.ch === c);

    // Kapitelrad och innehållsförteckning
    CH.forEach((name, c) => {
        const li = document.createElement('li'), b = document.createElement('button');
        b.type = 'button';
        b.innerHTML = '<span class="n" aria-hidden="true">' + (c + 1) + '</span><span class="sr-only">Kapitel ' + (c + 1) + ': </span>';
        b.append(document.createTextNode(name));
        b.onclick = () => go(firstOf(c), true);
        li.append(b); $('ut-rail').append(li);
        if (!$('ut-toc')) return;
        const t = document.createElement('li');
        const count = S.filter(s => s.ch === c).length;
        t.innerHTML = '<b aria-hidden="true">' + (c + 1) + '</b>';
        t.append(document.createTextNode(name));
        const n = document.createElement('span'); n.textContent = count + ' steg'; t.append(n);
        $('ut-toc').append(t);
    });

    function setCrop(s) {
        const inner = $('ut-inner');
        if (!zoom || s.crop[2] >= W) { inner.style.width = '100%'; inner.style.left = '0'; inner.style.top = '0'; return; }
        const [x, y, w] = s.crop, h = w * H / W;
        inner.style.width = (W / w * 100) + '%';
        inner.style.left = (-x / w * 100) + '%';
        inner.style.top = (-y / h * 100) + '%';
    }
    // Ytan anges som [x, y, bredd, höjd] i bildens pixlar; CSS gör den minst 44 px runt mittpunkten.
    function place(el, r) {
        el.style.setProperty('--cx', ((r[0] + r[2] / 2) / W * 100) + '%');
        el.style.setProperty('--cy', ((r[1] + r[3] / 2) / H * 100) + '%');
        el.style.setProperty('--w', (r[2] / W * 100) + '%');
        el.style.setProperty('--h', (r[3] / H * 100) + '%');
    }

    function go(n, moveFocus) {
        if (typeof videoMode !== 'undefined' && videoMode) { videoMode = false; pvid.pause(); stage.classList.remove('is-video'); player.hidden = true; }
        i = Math.max(-1, Math.min(N, n)); active = -1;
        $('ut-intro').hidden = i !== -1;
        // Kapitelraden och mätaren visas först när utbildningen har startat
        document.querySelector('.ut-top').hidden = i === -1;
        $('ut-lesson').hidden = !(i >= 0 && i < N);
        $('ut-done').hidden = i !== N;
        const curCh = i < 0 ? -1 : i < N ? S[i].ch : CH.length;
        [...$('ut-rail').children].forEach((li, c) => {
            const b = li.firstChild;
            if (c === curCh) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
            const idx = S.map((s, k) => s.ch === c ? k : -1).filter(k => k >= 0);
            b.classList.toggle('done', idx.every(k => doneStep[k]));
        });
        updateUrl();
        const nDone = doneStep.filter(Boolean).length;
        $('ut-meter-bar').style.width = (nDone / N * 100) + '%';
        $('ut-meter-text').textContent = i < 0 ? 'Inte påbörjad' : i < N ? 'Steg ' + (i + 1) + ' av ' + N : nDone + ' av ' + N + ' steg klara';
        if (moveFocus) window.scrollTo({ top: 0 });
        if (i >= 0 && i < N) renderStep();
        if (moveFocus) {
            const target = i < 0 ? $('ut-intro-title') : i < N ? $('ut-step-title') : $('ut-done-title');
            target.focus({ preventScroll: true });
        }
    }

    function renderStep() {
        const s = S[i], inner = $('ut-inner'), shot = $('ut-shot');
        shot.src = base + s.img;
        shot.alt = 'Skärmbild från Eneo: ' + s.title;
        inner.querySelectorAll('.ut-spot').forEach(e => e.remove());
        setCrop(s);
        $('ut-zoom').hidden = s.crop[2] >= W;
        $('ut-eyebrow').textContent = 'Steg ' + (i + 1) + ' av ' + N;
        $('ut-step-title').textContent = s.title;
        $('ut-step-text').textContent = s.text;
        $('ut-step-text').hidden = false;
        $('ut-spot-info').hidden = true;
        $('ut-prompt').hidden = !s.prompt;
        $('ut-prompt-text').textContent = s.prompt || '';
        setHint('', '');
        const chips = $('ut-chips'); chips.innerHTML = '';
        if (s.target) {
            $('ut-task').hidden = false; chips.hidden = true;
            $('ut-task-text').textContent = 'Klicka på: ' + s.target.l;
            const b = document.createElement('button');
            b.type = 'button'; b.className = 'ut-spot'; b.setAttribute('aria-label', 'Klicka här: ' + s.target.l);
            place(b, s.target.r);
            b.onclick = e => {
                e.stopPropagation(); b.classList.add('hit'); doneStep[i] = true;
                setHint('Rätt!', 'good');
                const at = i; setTimeout(() => { if (i === at) go(at + 1, true); }, 650);
            };
            inner.append(b);
            if (doneStep[i]) setHint('Det här steget är redan klart.', 'good');
        } else {
            $('ut-task').hidden = false; chips.hidden = false;
            $('ut-task-text').textContent = 'Klicka på de numrerade ytorna';
            s.spots.forEach((sp, k) => {
                const b = document.createElement('button');
                b.type = 'button'; b.className = 'ut-spot'; b.setAttribute('aria-label', (k + 1) + ': ' + sp.l);
                b.innerHTML = '<span class="tag" aria-hidden="true">' + (k + 1) + '</span>';
                place(b, sp.r);
                b.onclick = e => { e.stopPropagation(); pick(k); };
                inner.append(b);
                const li = document.createElement('li'), cb = document.createElement('button');
                cb.type = 'button';
                cb.innerHTML = '<span class="num" aria-hidden="true">' + (k + 1) + '</span>';
                cb.append(document.createTextNode(sp.l));
                cb.onclick = () => pick(k);
                li.append(cb); chips.append(li);
            });
            paintSpots();
        }
        $('ut-next').textContent = i === N - 1 ? 'Avsluta' : 'Nästa';
        if ($('ut-video-step-text')) $('ut-video-step-text').textContent = 'Se det här i videon (' + fmt(s.v || 0) + ')';
        placeCallout();
    }

    // Delbar länk: adressen visar alltid var man står, t.ex. #steg-6 eller #steg-6-yta-2 (vald yta), #klar
    function hashFor() {
        if (i < 0) return '';
        if (i >= N) return '#klar';
        return '#steg-' + (i + 1) + (active >= 0 ? '-yta-' + (active + 1) : '');
    }
    function updateUrl() {
        const h = hashFor();
        if (location.hash === h || (!h && !location.hash)) return;
        history.replaceState(null, '', h || location.pathname + location.search);
    }
    function readUrl() {
        const h = location.hash;
        if (h === '#klar') return { step: N, spot: -1 };
        const m = /^#steg-(\d+)(?:-yta-(\d+))?$/.exec(h);
        if (!m) return null;
        const step = Math.min(Math.max(parseInt(m[1], 10) - 1, 0), N - 1);
        const spot = m[2] && S[step].spots ? Math.min(parseInt(m[2], 10) - 1, S[step].spots.length - 1) : -1;
        return { step, spot };
    }
    function openFromUrl(moveFocus) {
        const t = readUrl();
        if (!t) return false;
        go(t.step, moveFocus);
        if (t.spot >= 0) pick(t.spot);
        return true;
    }
    window.addEventListener('hashchange', () => { if (hashFor() !== location.hash) openFromUrl(true); });

    // Knappen Kopiera länk
    const copyBtn = $('ut-copy');
    if (copyBtn) copyBtn.onclick = async () => {
        const url = location.href;
        let ok = false;
        try { await navigator.clipboard.writeText(url); ok = true; } catch (e) {
            const ta = document.createElement('textarea'); ta.value = url; ta.setAttribute('readonly', '');
            ta.style.position = 'fixed'; ta.style.opacity = '0'; document.body.append(ta); ta.select();
            try { ok = document.execCommand('copy'); } catch (e2) { ok = false; }
            ta.remove();
        }
        const st = $('ut-copy-status');
        st.textContent = ok ? 'Länken till ' + (i < N ? 'steg ' + (i + 1) : 'slutet') + ' är kopierad' : 'Kunde inte kopiera. Kopiera adressen i webbläsaren.';
        clearTimeout(copyBtn._t); copyBtn._t = setTimeout(() => { st.textContent = ''; }, 4000);
    };

    // Videoläge: videon tar över skärmbildens yta. Knappen ovanpå leder tillbaka till
    // det steg som videon har kommit till, så att man kan växla mellan video och utbildning.
    const stage = $('ut-stage'), player = $('ut-player'), pvid = $('ut-player-video');
    const fmt = t => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0');
    let videoMode = false;
    const stepAt = t => { let k = 0; S.forEach((st, n) => { if ((st.v || 0) <= t + 0.5) k = n; }); return k; };
    function updateBack() {
        const k = stepAt(pvid.currentTime || 0);
        $('ut-player-back-text').innerHTML = 'Tillbaka<span class="ut-long"> till utbildningen</span>, steg ' + (k + 1);
    }
    function openVideo(t) {
        if (!player) return;
        if (i < 0 || i >= N) go(stepAt(t), false);
        videoMode = true;
        stage.classList.add('is-video');
        player.hidden = false;
        alignPlayer();
        $('ut-zoom').hidden = true;
        // Landa en aning efter starttiden: hoppar Chromium exakt till en textningsrads gräns
        // ligger föregående rad kvar på skärmen tillsammans med nästa.
        const start = () => { try { pvid.currentTime = t > 0 ? t + 0.05 : 0; } catch (e) { /* metadata saknas än */ } updateBack(); pvid.play().catch(() => {}); };
        if (pvid.readyState >= 1) start();
        else { pvid.preload = 'metadata'; pvid.addEventListener('loadedmetadata', start, { once: true }); pvid.load(); }
        updateBack();
        $('ut-player-back').focus({ preventScroll: true });
    }
    // Spelaren läggs exakt över skärmbilden (på smala skärmar ligger bubblan under bilden)
    function alignPlayer() { player.style.top = $('ut-view').offsetTop + 'px'; }
    window.addEventListener('resize', () => { if (videoMode) alignPlayer(); });
    function closeVideo(toStep) {
        if (!videoMode) return;
        videoMode = false;
        pvid.pause();
        stage.classList.remove('is-video');
        player.hidden = true;
        if (toStep) { go(stepAt(pvid.currentTime || 0), true); }
    }
    if (player) {
        pvid.addEventListener('timeupdate', updateBack);
        pvid.addEventListener('seeked', updateBack);
        $('ut-player-back').onclick = () => closeVideo(true);
        $('ut-video-step').onclick = () => openVideo(S[i].v || 0);
        document.querySelectorAll('[data-ut-video]').forEach(b => {
            b.onclick = () => { go(0, false); openVideo(parseFloat(b.dataset.utVideo) || 0); };
        });
        // Esc lämnar videoläget (utom i helskärm, där webbläsaren hanterar Esc)
        document.addEventListener('keydown', e => { if (videoMode && e.key === 'Escape' && !document.fullscreenElement) closeVideo(true); });
    }

    function setHint(text, cls) { const h = $('ut-hint'); h.className = 'ut-hint' + (cls ? ' ' + cls : ''); h.textContent = text; }
    function pick(k) {
        active = k; seen[i].add(k); updateUrl();
        if (seen[i].size === S[i].spots.length) doneStep[i] = true;
        const sp = S[i].spots[k];
        // Bubblan flyttar till ytan och visar vad den visar
        $('ut-step-text').hidden = true;
        $('ut-spot-info').hidden = false;
        $('ut-spot-title').textContent = (k + 1) + '. ' + sp.l;
        $('ut-spot-text').textContent = sp.d;
        paintSpots();
        placeCallout();
    }
    function paintSpots() {
        const s = S[i], spots = $('ut-inner').querySelectorAll('.ut-spot'), items = $('ut-chips').querySelectorAll('button');
        s.spots.forEach((sp, k) => {
            spots[k].classList.toggle('seen', seen[i].has(k)); spots[k].classList.toggle('on', k === active);
            items[k].classList.toggle('seen', seen[i].has(k));
            items[k].setAttribute('aria-pressed', k === active ? 'true' : 'false');
        });
        const left = s.spots.length - seen[i].size;
        // När första ytan är öppnad räcker knapparna; uppmaningen behövs inte längre
        $('ut-task').hidden = seen[i].size > 0;
        setHint(left ? left + ' av ' + s.spots.length + ' ytor kvar' : 'Alla ytor utforskade. Gå vidare med Nästa.', left ? '' : 'good');
    }

    // Placera bubblan bredvid den yta den gäller, med en pil mot ytan.
    // På smala skärmar ligger bubblan i stället under bilden.
    const narrow = window.matchMedia('(max-width: 759px)');
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    function placeCallout() {
        if (i < 0 || i >= N) return;
        const stage = $('ut-stage'), c = $('ut-callout'), spots = $('ut-inner').querySelectorAll('.ut-spot');
        if (narrow.matches || !spots.length) { c.removeAttribute('data-side'); c.style.left = c.style.top = ''; return; }
        const s = S[i];
        let k = 0;
        if (!s.target) { k = active >= 0 ? active : Math.max(0, s.spots.findIndex((sp, n) => !seen[i].has(n))); }
        const sr = stage.getBoundingClientRect(), ar = spots[k].getBoundingClientRect();
        const cw = c.offsetWidth, chh = c.offsetHeight, gap = 18;
        const ax = ar.left - sr.left, ay = ar.top - sr.top, aw = ar.width, ah = ar.height;
        const clamp = (v, lo, hi) => Math.min(Math.max(v, lo), Math.max(hi, lo));
        // Andra ytor i bilden som bubblan inte får täcka
        const others = [...spots].filter((e, n) => n !== k).map(e => {
            const r = e.getBoundingClientRect();
            return { l: r.left - sr.left, t: r.top - sr.top, r: r.right - sr.left, b: r.bottom - sr.top };
        });
        // Bubblan får gå utanför bilden (men inte utanför fönstret eller upp under bannern)
        const minL = 8 - sr.left, maxR = document.documentElement.clientWidth - 8 - sr.left;
        const minT = 52 - sr.top;
        const vTop = clamp(ay + ah / 2 - chh / 2, Math.max(0, minT), sr.height - chh);
        const hLeft = clamp(ax + aw / 2 - cw / 2, minL, maxR - cw);
        const cand = [];
        if (ax + aw + gap + cw <= maxR) cand.push({ side: 'right', left: ax + aw + gap, top: vTop });
        if (ax - gap - cw >= minL) cand.push({ side: 'left', left: ax - gap - cw, top: vTop });
        cand.push({ side: 'below', left: hLeft, top: ay + ah + gap });
        if (ay - gap - chh >= minT) cand.push({ side: 'above', left: hLeft, top: ay - gap - chh });
        // Reserv: under hela bilden, där bubblan aldrig täcker en yta
        cand.push({ side: 'below', left: hLeft, top: Math.max(sr.height, ay + ah) + gap });
        const overlap = o => others.reduce((sum, r) => {
            const w = Math.min(o.left + cw, r.r) - Math.max(o.left, r.l), h = Math.min(o.top + chh, r.b) - Math.max(o.top, r.t);
            return sum + (w > 0 && h > 0 ? w * h : 0);
        }, 0);
        // Täcka en annan yta är värst; att hamna utanför bilden är mindre illa
        const outside = o => cw * chh - Math.max(0, Math.min(o.left + cw, sr.width) - Math.max(o.left, 0)) * Math.max(0, Math.min(o.top + chh, sr.height) - Math.max(o.top, 0));
        const score = o => overlap(o) * 1000 + outside(o);
        const best = cand.reduce((x, y) => score(y) < score(x) ? y : x);
        const side = best.side, left = best.left, top = best.top;
        if (side === 'right' || side === 'left') c.style.setProperty('--arrow', clamp(ay + ah / 2 - top, 20, chh - 20) + 'px');
        else c.style.setProperty('--arrow', clamp(ax + aw / 2 - left, 20, cw - 20) + 'px');
        c.dataset.side = side;
        c.style.left = left + 'px';
        c.style.top = top + 'px';
        // Hamnar bubblan nedanför fönstret: skrolla så att den syns
        const bottom = sr.top + top + chh + 12;
        if (bottom > window.innerHeight) window.scrollBy({ top: bottom - window.innerHeight, behavior: reduceMotion.matches ? 'auto' : 'smooth' });
    }
    window.addEventListener('resize', placeCallout);
    $('ut-inner').addEventListener('transitionend', e => { if (e.propertyName === 'width') placeCallout(); });
    $('ut-shot').addEventListener('load', placeCallout);

    // Klick bredvid en yta: visa var man ska klicka
    $('ut-view').onclick = () => {
        if (i < 0 || i >= N) return;
        const s = S[i], v = $('ut-view');
        setHint(s.target ? 'Inte där. Leta efter den orange ramen: ' + s.target.l + '.' : 'Klicka på en av de numrerade ytorna.', '');
        v.classList.remove('miss'); void v.offsetWidth; v.classList.add('miss');
    };
    $('ut-zoom').onclick = () => {
        zoom = !zoom;
        $('ut-zoom').textContent = zoom ? 'Visa hela skärmen' : 'Zooma in';
        $('ut-zoom').setAttribute('aria-pressed', zoom ? 'true' : 'false');
        setCrop(S[i]);
        if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) placeCallout();
    };
    document.querySelectorAll('[data-ut-start]').forEach(b => { b.onclick = () => go(0, true); });
    $('ut-prev').onclick = () => go(i - 1, true);
    $('ut-next').onclick = () => go(i + 1, true);
    $('ut-restart').onclick = () => { seen.forEach(x => x.clear()); doneStep.fill(false); go(-1, true); };
    $('ut-review').onclick = () => go(0, true);
    // Piltangenterna bläddrar mellan stegen, utom när fokus ligger i en lista eller kapitelraden
    document.addEventListener('keydown', e => {
        if (i < 0 || i >= N || videoMode || e.altKey || e.ctrlKey || e.metaKey || e.target.closest('.ut-chips, .ut-rail, video')) return;
        if (e.key === 'ArrowRight') go(i + 1, true);
        if (e.key === 'ArrowLeft') go(i - 1, true);
    });

    if (!openFromUrl(false)) go(-1, false);
})();
