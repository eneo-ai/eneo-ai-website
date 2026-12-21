/* Skapa utbildningar: kopiera-knapp för exempeltexten till Claude Code.
   Knappen är dold i HTML och visas bara när webbläsaren kan kopiera. */
(function () {
    if (!navigator.clipboard || !window.isSecureContext) return;
    document.querySelectorAll('[data-copy]').forEach(function (btn) {
        var source = document.getElementById(btn.getAttribute('data-copy'));
        var label = btn.querySelector('.su-copy-label');
        var status = btn.parentNode.querySelector('[data-copy-status]');
        if (!source || !label) return;
        var timer;
        // data-copy-join="space": radbrytningarna finns bara för visningen, kopiera som en mening.
        // Utan attributet behålls raderna (till exempel kommandon som körs ett i taget).
        var text = function () {
            var s = source.textContent.trim();
            return btn.getAttribute('data-copy-join') === 'space' ? s.replace(/\s*\n\s*/g, ' ') : s;
        };
        btn.hidden = false;
        btn.addEventListener('click', function () {
            navigator.clipboard.writeText(text()).then(function () {
                label.textContent = 'Kopierad';
                btn.classList.add('is-copied');
                if (status) status.textContent = 'Kopierat till urklipp.';
            }, function () {
                label.textContent = 'Gick inte att kopiera';
                if (status) status.textContent = 'Det gick inte att kopiera. Markera texten och kopiera den själv.';
            });
            clearTimeout(timer);
            timer = setTimeout(function () {
                label.textContent = 'Kopiera';
                btn.classList.remove('is-copied');
                if (status) status.textContent = '';
            }, 2500);
        });
    });
})();
