/* Året med Eneo: bläddring mellan korten och musikspelaren i listen överst. */
(function () {
    var $ = function (id) { return document.getElementById(id); };
    var deck = $('deck'), slides = Array.prototype.slice.call(deck.children);
    var prog = $('prog'), nav = $('nav'), prev = $('prev'), next = $('next'), status = $('status');
    var last = slides.length - 1, shown = -1;
    var reduced = matchMedia('(prefers-reduced-motion: reduce)');

    prog.innerHTML = slides.map(function () { return '<i></i>'; }).join('');

    function cur() { return Math.round(deck.scrollLeft / deck.clientWidth); }
    function go(i) {
        deck.scrollTo({
            left: Math.max(0, Math.min(last, i)) * deck.clientWidth,
            behavior: reduced.matches ? 'auto' : 'smooth'
        });
    }
    function sync() {
        var c = cur();
        if (c === shown) return;
        var first = shown === -1;
        shown = c;
        Array.prototype.forEach.call(prog.children, function (e, i) { e.classList.toggle('on', i <= c); });
        // Bara kortet som syns går att nå med tangentbord och skärmläsare
        slides.forEach(function (s, i) { s.inert = i !== c; });
        nav.className = 'nav ' + slides[c].classList[1]; // knapparna följer kortets färger
        nav.hidden = c === 0; // första kortet har egna startknappar
        next.textContent = c === last ? 'Börja om' : 'Nästa';
        if (!first) {
            var h = slides[c].querySelector('h1, h2');
            status.textContent = 'Kort ' + (c + 1) + ' av ' + slides.length + ': ' + h.textContent;
        }
    }

    // Kort som är högre än skärmen ska gå att rulla med tangentbordet
    function scrollable() {
        slides.forEach(function (slide, i) {
            var s = slide.firstElementChild;
            if (s.scrollHeight > s.clientHeight) {
                s.tabIndex = 0;
                s.setAttribute('role', 'group');
                s.setAttribute('aria-label', 'Kort ' + (i + 1));
            } else {
                s.removeAttribute('tabindex');
                s.removeAttribute('aria-label');
                s.removeAttribute('role');
            }
        });
    }

    deck.addEventListener('scroll', sync, { passive: true });
    // Behåll samma kort när fönstret ändrar storlek
    addEventListener('resize', function () {
        deck.scrollTo({ left: shown * deck.clientWidth, behavior: 'auto' });
        scrollable();
    });
    if (window.ResizeObserver) new ResizeObserver(scrollable).observe(deck);
    if (document.fonts) document.fonts.ready.then(scrollable);
    document.querySelectorAll('details').forEach(function (d) { d.addEventListener('toggle', scrollable); });
    prev.addEventListener('click', function () {
        if (cur() === 1) deck.focus({ preventScroll: true });
        go(cur() - 1);
    });
    next.addEventListener('click', function () {
        if (cur() < last) { go(cur() + 1); return; }
        deck.focus({ preventScroll: true });
        go(0);
    });
    document.querySelectorAll('[data-next]').forEach(function (b) {
        b.addEventListener('click', function () {
            deck.focus({ preventScroll: true });
            go(cur() + 1);
        });
    });
    addEventListener('keydown', function (e) {
        // Piltangenterna spolar i låten när reglaget har fokus
        if (e.target.tagName === 'INPUT' || e.altKey || e.ctrlKey || e.metaKey) return;
        var y = { ArrowDown: 80, ArrowUp: -80 }[e.key];
        if (e.key === 'ArrowRight') go(cur() + 1);
        else if (e.key === 'ArrowLeft') go(cur() - 1);
        else if (y) slides[cur()].firstElementChild.scrollBy({ top: y });
        else return;
        e.preventDefault();
    });

    /* ── Musik ── Webbläsare blockerar ljud som startar av sig själv, så låten
       startas med ett klick: "Starta med musik" eller spela-knappen i listen. */
    var audio = $('song'), play = $('play'), mute = $('mute'), seek = $('seek'), time = $('time');
    audio.volume = 0.7;

    function mmss(s) { s = Math.floor(s); return Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2); }
    function total() { return isFinite(audio.duration) ? audio.duration : Number(seek.max); }
    function paint() {
        var t = audio.currentTime;
        seek.value = t;
        seek.style.setProperty('--p', (t / total() * 100) + '%');
        seek.setAttribute('aria-valuetext', mmss(t) + ' av ' + mmss(total()));
        time.textContent = mmss(t) + ' / ' + mmss(total());
    }
    function start() {
        var p = audio.play();
        if (p) p.catch(function (err) {
            if (err.name !== 'AbortError') status.textContent = 'Det gick inte att spela låten.';
        });
    }
    function playState() {
        play.classList.toggle('is-on', !audio.paused);
        play.setAttribute('aria-label', audio.paused ? 'Spela låten' : 'Pausa låten');
        play.title = audio.paused ? 'Spela' : 'Pausa';
    }
    function muteState() {
        mute.classList.toggle('is-on', audio.muted);
        mute.setAttribute('aria-label', audio.muted ? 'Slå på ljudet' : 'Stäng av ljudet');
        mute.title = audio.muted ? 'Slå på ljudet' : 'Stäng av ljudet';
    }

    play.addEventListener('click', function () { if (audio.paused) start(); else audio.pause(); });
    mute.addEventListener('click', function () { audio.muted = !audio.muted; });
    $('start-music').addEventListener('click', function () { audio.muted = false; start(); });
    $('start-silent').addEventListener('click', function () { audio.pause(); });
    seek.addEventListener('input', function () { audio.currentTime = Number(seek.value); paint(); });
    audio.addEventListener('play', playState);
    audio.addEventListener('pause', playState);
    audio.addEventListener('volumechange', muteState);
    audio.addEventListener('timeupdate', paint);
    audio.addEventListener('loadedmetadata', function () { seek.max = Math.floor(audio.duration); paint(); });
    if ('mediaSession' in navigator && window.MediaMetadata) {
        navigator.mediaSession.metadata = new MediaMetadata({ title: 'Går det i Eneo?', artist: 'Eneo', album: 'Året med Eneo 2026' });
    }

    paint();
    sync();
    scrollable();
})();
