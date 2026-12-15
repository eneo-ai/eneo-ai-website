/* Önskelistan i Jul med Eneo (jul/onska-av-tomten.html).
   Brevet skickas i bakgrunden till formulärtjänsten (repot eneo-formular, formuläret
   jul-onskningar-2026). Inget anrop görs förrän besökaren klickar på knappen.
   Varje önskan kräver en löst ALTCHA-utmaning (proof-of-work): webbläsaren letar fram talet n
   där SHA-256(salt + n) är lika med utmaningen. Tomten skojar om det som en Grinch-kontroll. */
(() => {
    // Sidans CSP stoppar inline-händelsehanterare (onclick), så temaknappen och mobilmenyn kopplas in här
    const themeBtn = document.getElementById('theme-toggle');
    const menuBtn = document.getElementById('mobile-menu-btn');
    if (window.Eneo && themeBtn && !themeBtn.hasAttribute('onclick')) themeBtn.addEventListener('click', () => window.Eneo.toggleTheme());
    if (window.Eneo && menuBtn && !menuBtn.hasAttribute('onclick')) menuBtn.addEventListener('click', () => window.Eneo.toggleMobileMenu());

    const form = document.getElementById('wish-form');
    if (!form) return;

    const santa = document.getElementById('wish-santa');
    const say = document.getElementById('wish-say');
    const tries = document.getElementById('wish-tries');
    const text = document.getElementById('wish-text');
    const count = document.getElementById('wish-count');
    const send = document.getElementById('wish-send');
    const again = document.getElementById('wish-again');

    // Lokalt används formulärtjänsten på localhost:8081 (make run i eneo-formular)
    const isLocal = ['localhost', '127.0.0.1'].includes(location.hostname);
    const api = isLocal ? form.dataset.apiLocal : form.dataset.api;
    const openedAt = Date.now();
    const max = Number(text.getAttribute('maxlength')) || 500;
    const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
    const number = (n) => n.toLocaleString('sv-SE');

    // Tomten byter min och säger något nytt. Pratbubblan är en statusruta, så skärmläsare läser upp den.
    function speak(mood, ...lines) {
        santa.dataset.mood = mood;
        say.replaceChildren(...lines.map((line) => {
            const p = document.createElement('p');
            p.textContent = line;
            return p;
        }));
    }

    function updateCount() {
        count.textContent = `${number(text.value.length)} / ${number(max)}`;
    }
    text.addEventListener('input', updateCount);
    updateCount();

    // ── Fältfel ──
    const fieldMessages = {
        required: 'Skriv din önskan innan du skickar brevet.',
        too_long: 'Önskan är för lång. Korta ned den till högst 500 tecken.',
        invalid_chars: 'Önskan innehåller tecken som inte är tillåtna.',
        invalid_type: 'Önskan kunde inte läsas. Försök skriva den igen.'
    };

    function clearError() {
        form.querySelectorAll('.field-error').forEach((el) => el.remove());
        text.removeAttribute('aria-invalid');
        text.setAttribute('aria-describedby', 'wish-hint');
    }

    function showError(code) {
        const msg = document.createElement('p');
        msg.id = 'wish-text-error';
        msg.className = 'field-error';
        msg.textContent = fieldMessages[code] || 'Kontrollera önskan och försök igen.';
        text.insertAdjacentElement('afterend', msg);
        text.setAttribute('aria-invalid', 'true');
        text.setAttribute('aria-describedby', 'wish-text-error wish-hint');
    }

    // ── ALTCHA: leta fram talet i omgångar, så att sidan inte fryser medan det räknas ──
    async function solveChallenge(c, onProgress) {
        const encoder = new TextEncoder();
        const target = new Uint8Array(c.challenge.match(/../g).map((h) => parseInt(h, 16)));
        const equals = (buf) => {
            const a = new Uint8Array(buf);
            for (let i = 0; i < a.length; i++) if (a[i] !== target[i]) return false;
            return true;
        };
        const batch = 1000;
        for (let start = 0; start <= c.maxnumber; start += batch) {
            const end = Math.min(start + batch, c.maxnumber + 1);
            const work = [];
            for (let n = start; n < end; n++) {
                work.push(crypto.subtle.digest('SHA-256', encoder.encode(c.salt + n)));
            }
            const hashes = await Promise.all(work);
            for (let i = 0; i < hashes.length; i++) {
                if (equals(hashes[i])) return start + i;
            }
            onProgress(end);
        }
        return null;
    }

    async function proofOfWork() {
        const res = await fetch(api + '/challenge', { mode: 'cors', credentials: 'omit', referrerPolicy: 'no-referrer' });
        if (!res.ok) return { status: res.status, body: await res.json().catch(() => ({})) };
        const c = await res.json();
        tries.hidden = false;
        const found = await solveChallenge(c, (n) => {
            tries.textContent = `Nissarna har provat ${number(n)} svar …`;
        });
        if (found === null) return { status: 400, body: { error: 'altcha' } };
        tries.textContent = `Nissarna hittade svaret efter ${number(found + 1)} försök.`;
        const payload = { algorithm: c.algorithm, challenge: c.challenge, number: found, salt: c.salt, signature: c.signature };
        return { altcha: btoa(JSON.stringify(payload)) };
    }

    // ── Tomtens svar när något går fel ──
    function sorry(status, body) {
        if (status === 403 && body.error === 'closed') {
            return ['Oj, min brevlåda är redan stängd för i år.', 'Tack ändå, och god jul!'];
        }
        if (status === 400 && body.error === 'altcha') {
            return ['Hm, klurigheten gick inte ihop den här gången.', 'Klicka på knappen igen, så räknar nissarna en gång till.'];
        }
        if (status === 429) {
            return ['Ho ho, så många önskningar på kort tid! Jag behöver hämta andan.', 'Försök igen om en stund.'];
        }
        if (status === 503) {
            return ['Säcken är alldeles full! Jag får inte plats med fler önskningar i år.', 'Tack ändå, och god jul!'];
        }
        if (status === 413) {
            return ['Det var ett långt brev! Det får inte plats i säcken.', 'Korta ned önskan lite och försök igen.'];
        }
        return ['Nu blev det något fel i postgången till Nordpolen.', 'Försök igen om en stund.'];
    }

    function busy(on) {
        send.disabled = on;
        text.readOnly = on;
        send.textContent = on ? 'Tomten läser …' : 'Lägg önskan i säcken';
    }

    form.addEventListener('submit', async (event) => {
        event.preventDefault();
        if (send.disabled) return;
        clearError();

        if (text.value.trim() === '') {
            showError('required');
            speak('curious', 'Hm, brevet är ju tomt!', 'Skriv vad du önskar dig, så tar jag hand om resten.');
            text.focus();
            return;
        }

        busy(true);
        speak('checking',
            'Vänta lite nu … du är väl inte Grinchen? Han försöker sno min önskelista varje år.',
            'Din dator får lösa en liten klurighet åt mig först. Du behöver inte göra något, den räknar ut svaret själv på ett ögonblick.');
        tries.textContent = '';

        try {
            // Grinch-kontrollen visas en liten stund även när datorn är snabb, så att man hinner läsa
            const [pow] = await Promise.all([proofOfWork(), wait(2600)]);
            if (!pow.altcha) {
                speak('curious', ...sorry(pow.status, pow.body));
                tries.hidden = true;
                return;
            }

            speak('happy', 'Klurigheten är löst! Ingen Grinch här, bara en riktig Eneo-vän.', 'Då lägger jag brevet i säcken …');
            const [res] = await Promise.all([
                fetch(api + '/submissions', {
                    method: 'POST',
                    mode: 'cors',
                    credentials: 'omit',
                    referrerPolicy: 'no-referrer',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        wish: text.value,
                        website: form.elements.namedItem('website').value,
                        elapsed: Math.round((Date.now() - openedAt) / 1000),
                        altcha: pow.altcha
                    })
                }),
                wait(1200)
            ]);
            tries.hidden = true;

            if (res.status === 201) {
                speak('happy', 'Ho ho ho! Nu ligger din önskan i säcken.',
                    'Tack! Jag lämnar över den till dem som utvecklar Eneo. Har du fler önskningar? Skriv gärna en till.');
                form.classList.add('is-sent');
                send.hidden = true;
                again.hidden = false;
                again.focus();
                return;
            }

            const body = await res.json().catch(() => ({}));
            if (res.status === 400 && body.errors && body.errors.wish) {
                showError(body.errors.wish);
                speak('curious', 'Hm, något i brevet behöver rättas innan det får plats i säcken.', 'Titta på önskan och försök igen.');
                busy(false);
                text.focus();
                return;
            }
            speak('curious', ...sorry(res.status, body));
        } catch {
            tries.hidden = true;
            speak('curious', 'Det verkar blåsa snöstorm på vägen till Nordpolen, jag nådde inte fram.', 'Kontrollera anslutningen och försök igen.');
        } finally {
            if (!form.classList.contains('is-sent')) busy(false);
        }
    });

    // Ny önskan: töm brevet och låt tomten bli nyfiken igen
    again.addEventListener('click', () => {
        form.reset();
        form.classList.remove('is-sent');
        clearError();
        busy(false);
        send.hidden = false;
        again.hidden = true;
        updateCount();
        speak('curious', 'Ho ho, fler önskningar! Jag lyssnar.', 'Skriv på, så lägger jag även den här i säcken.');
        text.focus();
    });
})();
