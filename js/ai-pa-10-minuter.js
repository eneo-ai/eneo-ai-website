// AI på 10 minuter – stegvis navigering och kontrollfrågor.
//
// Utan JavaScript visas alla steg under varandra och kapitelraden fungerar
// som vanliga ankarlänkar. Med JavaScript visas ett steg i taget. Adressens
// #-del hålls i synk, så att bakåtknappen, omladdning och delade länkar
// leder till rätt kapitel. Inget sparas och inget skickas någonstans.
(function () {
    'use strict';

    var steps = Array.prototype.slice.call(document.querySelectorAll('.k10-step'));
    if (!steps.length) return;

    var root = document.documentElement;
    root.classList.add('k10-js');

    var stepperItems = Array.prototype.slice.call(document.querySelectorAll('#k10-stepper li'));
    var baseTitle = document.title;
    var ids = steps.map(function (step) { return step.id; });
    var current = -1;

    function indexFromHash() {
        var id;
        try { id = decodeURIComponent(window.location.hash.slice(1)); } catch (e) { return 0; }
        var idx = ids.indexOf(id);
        return idx === -1 ? 0 : idx;
    }

    function headingOf(step) {
        return step.querySelector('.k10-step-title');
    }

    function render(idx, options) {
        options = options || {};
        current = idx;

        steps.forEach(function (step, i) {
            step.classList.toggle('is-active', i === idx);
        });

        stepperItems.forEach(function (li, i) {
            var link = li.querySelector('a');
            li.classList.toggle('is-current', i === idx);
            li.classList.toggle('is-done', i < idx);
            if (!link) return;
            if (i === idx) link.setAttribute('aria-current', 'step');
            else link.removeAttribute('aria-current');
        });

        var heading = headingOf(steps[idx]);
        document.title = idx === 0 || !heading
            ? baseTitle
            : heading.textContent.trim() + ' – ' + baseTitle;

        if (options.scroll !== false) {
            window.scrollTo({ top: 0, left: 0, behavior: 'instant' });
        }
        if (options.focus && heading) {
            heading.setAttribute('tabindex', '-1');
            heading.focus({ preventScroll: true });
        }
    }

    function goTo(idx) {
        idx = Math.max(0, Math.min(steps.length - 1, idx));
        var hash = '#' + ids[idx];
        if (window.location.hash !== hash) {
            history.pushState({ k10: idx }, '', hash);
        }
        render(idx, { focus: true });
    }

    // Fångar klick på länkar till ett steg, oavsett var på sidan de finns.
    // Lyssnaren ligger i fångstfasen så att den hinner före sajtens allmänna
    // mjukrullning för ankarlänkar (js/main.js).
    document.addEventListener('click', function (event) {
        if (event.defaultPrevented || event.button !== 0 ||
            event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        var link = event.target.closest && event.target.closest('a[href^="#"]');
        if (!link) return;
        var idx = ids.indexOf(link.getAttribute('href').slice(1));
        if (idx === -1) return;
        event.preventDefault();
        event.stopPropagation();
        goTo(idx);
    }, true);

    function syncFromHash() {
        var idx = indexFromHash();
        if (idx !== current) render(idx, { focus: true });
    }
    window.addEventListener('popstate', syncFromHash);
    window.addEventListener('hashchange', syncFromHash);

    render(indexFromHash(), { scroll: false });

    // ── Kontrollfrågor ──
    Array.prototype.forEach.call(document.querySelectorAll('[data-quiz]'), function (quiz) {
        var feedback = quiz.querySelector('.k10-quiz-feedback');
        var options = Array.prototype.slice.call(quiz.querySelectorAll('.k10-quiz-option'));
        if (!feedback) return;

        quiz.addEventListener('change', function (event) {
            var input = event.target;
            if (!input.matches || !input.matches('input[type="radio"]')) return;
            var correct = input.hasAttribute('data-correct');

            options.forEach(function (option) {
                option.classList.remove('is-correct', 'is-wrong');
            });
            input.closest('.k10-quiz-option').classList.add(correct ? 'is-correct' : 'is-wrong');

            // Inledningen ("Rätt." / "Inte riktigt.") sätts i fetstil.
            var text = input.getAttribute('data-feedback') || '';
            var lead = /^(Rätt\.|Inte riktigt\.)\s*/.exec(text);
            feedback.textContent = '';
            if (lead) {
                var strong = document.createElement('strong');
                strong.textContent = lead[1];
                feedback.appendChild(strong);
                feedback.appendChild(document.createTextNode(' ' + text.slice(lead[0].length)));
            } else {
                feedback.textContent = text;
            }
            feedback.classList.toggle('is-correct', correct);
            feedback.hidden = false;
        });
    });
})();
