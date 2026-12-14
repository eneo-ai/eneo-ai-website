// Jul med Eneo: tidiga julklappar som delas ut då och då under december.
//
// Används av översikten (jul-med-eneo.html) och av sidorna för varje klapp (jul/*.html).
// data-publiceras="ÅÅÅÅ-MM-DD" anger vilken dag en klapp delas ut (svensk tid).
// Saknas attributet räknas klappen som utdelad.
//
// Utan JavaScript visas allt direkt. Datumstyrningen är en lek, inget skydd:
// sidorna ligger på webbplatsen i förväg och går att läsa i källkoden. Ska en
// klapp vara hemlig publiceras dess sida först den dag den får synas.
//
// Testa andra datum: lägg till ?datum=2026-12-10 i adressen.

(function () {
    'use strict';

    function pad(n) { return (n < 10 ? '0' : '') + n; }

    // Dagens datum i svensk tid, som ÅÅÅÅ-MM-DD
    function todayInSweden() {
        var match = /[?&]datum=(\d{4}-\d{2}-\d{2})(?:&|$)/.exec(window.location.search);
        if (match) return match[1];
        var test = document.documentElement.getAttribute('data-test-datum');
        if (test && /^\d{4}-\d{2}-\d{2}$/.test(test)) return test;
        try {
            var parts = new Intl.DateTimeFormat('en-CA', {
                timeZone: 'Europe/Stockholm', year: 'numeric', month: '2-digit', day: '2-digit'
            }).formatToParts(new Date());
            var out = {};
            parts.forEach(function (p) { out[p.type] = p.value; });
            return out.year + '-' + out.month + '-' + out.day;
        } catch (e) {
            var d = new Date();
            return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
        }
    }

    function isOut(el, today) {
        var date = el.getAttribute('data-publiceras');
        return !date || today >= date;
    }

    var today = todayInSweden();

    // ── Snöfallet ──
    // Snön rör sig bara när klassen jul-snow-on finns på <html>, och då visas också knappen som
    // pausar den (WCAG 2.2.2). Valet sparas i webbläsaren. Den som har bett om minskad rörelse
    // får stilla snö och ingen knapp.
    var snowBtns = Array.prototype.slice.call(document.querySelectorAll('[data-snow-toggle]'));
    if (snowBtns.length && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        var snowPaused = false;
        try { snowPaused = window.localStorage.getItem('jul-sno') === 'av'; } catch (e) { /* ingen lagring */ }
        var renderSnow = function () {
            document.documentElement.classList.toggle('jul-snow-on', !snowPaused);
            snowBtns.forEach(function (btn) {
                btn.textContent = snowPaused ? 'Starta snöfallet' : 'Pausa snöfallet';
                btn.hidden = false;
            });
        };
        snowBtns.forEach(function (btn) {
            btn.addEventListener('click', function () {
                snowPaused = !snowPaused;
                try { window.localStorage.setItem('jul-sno', snowPaused ? 'av' : 'pa'); } catch (e) { /* ingen lagring */ }
                renderSnow();
            });
        });
        renderSnow();
    }

    // ── Översikten ──
    var grid = document.getElementById('gifts-grid');
    if (grid) {
        var year = grid.getAttribute('data-year');
        var gifts = Array.prototype.slice.call(grid.querySelectorAll('.gift'));
        var out = [];
        var upcoming = 0;

        gifts.forEach(function (gift) {
            var published = isOut(gift, today);
            gift.hidden = !published;
            if (published) out.push(gift); else upcoming += 1;
        });

        // Klapparna står med nyaste överst i HTML-filen: den första utdelade är den senaste
        if (out.length) out[0].classList.add('is-latest');

        // "Fler klappar är på väg" visas till och med julafton, eller så länge något är schemalagt
        var seasonOver = today > year + '-12-24';
        var allOut = seasonOver || (upcoming === 0 && today >= year + '-12-24');
        var teaser = document.getElementById('gifts-teaser');
        if (teaser) teaser.classList.toggle('is-visible', !allOut);

        var statusEl = document.getElementById('gifts-status');
        if (statusEl) {
            var n = out.length;
            var text;
            if (n === 0) {
                text = 'Första klappen delas ut i december.';
            } else if (allOut) {
                text = (n === 1 ? '1 klapp' : n + ' klappar') + ' att öppna. ' + (seasonOver ? 'God fortsättning!' : 'God jul!');
            } else {
                text = (n === 1 ? '1 klapp utdelad' : n + ' klappar utdelade') + ' hittills. Fler är på väg.';
            }
            statusEl.textContent = text;
        }
    }

    // ── Jultomten i kälken (finns på både översikten och klappsidorna) ──
    // Påskägg: klick på tomten i kälken. Han vänder, kör in i bild, kliver ur och önskar god jul.
    // Ett klick till, på kälken eller tomten, skickar iväg honom igen.
    var santa = document.getElementById('jul-santa');
    var sledBtn = document.getElementById('jul-sled-btn');
    var bubble = document.getElementById('jul-bubble');
    var standing = document.getElementById('jul-santa-standing');
    if (santa && sledBtn && bubble) {
        var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        var bubbleTimer = null;
        var toggleSanta = function () {
            var out = !santa.classList.contains('is-out');
            santa.classList.toggle('is-out', out);
            sledBtn.setAttribute('aria-label', out ? 'Vinka hej då till tomten' : 'Hälsa på tomten');
            window.clearTimeout(bubbleTimer);
            if (out) {
                // Bubblan kommer när tomten har klivit ur kälken
                bubbleTimer = window.setTimeout(function () {
                    bubble.textContent = 'God jul!';
                    bubble.classList.add('is-visible');
                }, reduceMotion ? 0 : 2100);
            } else {
                bubble.classList.remove('is-visible');
                bubble.textContent = '';
            }
        };
        sledBtn.addEventListener('click', toggleSanta);
        if (standing) standing.addEventListener('click', toggleSanta);
    }

    // ── Sidan för en enskild klapp ──
    var page = document.querySelector('.gift-page');
    if (page) {
        var card = document.getElementById('gift-card');
        var locked = document.getElementById('gift-locked');
        if (card && locked && !isOut(page, today)) {
            card.hidden = true;
            locked.hidden = false;
        }

        var copyBtn = document.getElementById('gift-copy');
        var copyLive = document.getElementById('gift-copy-live');
        if (copyBtn && navigator.clipboard && navigator.clipboard.writeText) {
            copyBtn.hidden = false;
            copyBtn.addEventListener('click', function () {
                navigator.clipboard.writeText(copyBtn.getAttribute('data-url')).then(function () {
                    copyBtn.textContent = 'Länken är kopierad';
                    if (copyLive) copyLive.textContent = 'Länken är kopierad.';
                    window.setTimeout(function () {
                        copyBtn.textContent = 'Kopiera länk';
                        if (copyLive) copyLive.textContent = '';
                    }, 2500);
                }, function () {
                    copyBtn.textContent = 'Det gick inte att kopiera';
                    if (copyLive) copyLive.textContent = 'Det gick inte att kopiera länken.';
                    window.setTimeout(function () {
                        copyBtn.textContent = 'Kopiera länk';
                        if (copyLive) copyLive.textContent = '';
                    }, 2500);
                });
            });
        }
    }

    // ── Förhandsvisning av mallar i en modal (klistermärkesklappen) ──
    // Bildlänken pekar på originalbilden, så utan JavaScript (eller utan stöd för <dialog>)
    // öppnas bilden direkt. <dialog> med showModal() håller fokus i rutan, stängs med Esc
    // och gör resten av sidan otillgänglig medan den är öppen.
    var lightbox = document.getElementById('gift-lightbox');
    if (lightbox && typeof lightbox.showModal === 'function') {
        var lbTitle = lightbox.querySelector('.gift-lightbox-title');
        var lbImg = lightbox.querySelector('.gift-lightbox-img');
        var lbDl = lightbox.querySelector('.gift-lightbox-dl');
        var lbDlName = lightbox.querySelector('.gift-lightbox-dl-name');
        var lbDlSize = lightbox.querySelector('.gift-lightbox-dl-size');
        var lbOpener = null;

        Array.prototype.forEach.call(document.querySelectorAll('.gift-sticker-zoom'), function (link) {
            link.addEventListener('click', function (event) {
                // Ctrl/Cmd-klick och mittenklick öppnar bilden i en ny flik som vanligt
                if (event.ctrlKey || event.metaKey || event.shiftKey || event.button !== 0) return;
                event.preventDefault();
                lbOpener = link;
                var title = link.getAttribute('data-title');
                lbTitle.textContent = title;
                lbImg.src = link.getAttribute('href');
                lbImg.alt = link.getAttribute('data-alt');
                lbDl.href = link.getAttribute('href');
                lbDlName.textContent = ' ' + title + ',';
                lbDlSize.textContent = link.getAttribute('data-size');
                lightbox.showModal();
            });
        });

        lightbox.querySelector('[data-lightbox-close]').addEventListener('click', function () {
            lightbox.close();
        });
        // Klick på den mörka bakgrunden utanför rutan stänger den
        lightbox.addEventListener('click', function (event) {
            if (event.target === lightbox) {
                var r = lightbox.getBoundingClientRect();
                var inside = event.clientX >= r.left && event.clientX <= r.right && event.clientY >= r.top && event.clientY <= r.bottom;
                if (!inside) lightbox.close();
            }
        });
        lightbox.addEventListener('close', function () {
            lbImg.removeAttribute('src');
            if (lbOpener) lbOpener.focus();
        });
    }
})();
