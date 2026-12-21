# Checklista: ny utbildningssida ur mallen

Mallen är `utbildning/personlig-assistent.html`. Kopiera den till
`utbildning/<slug>.html` och byt varje punkt nedan. Sök efter texterna i
citattecken. Lämna banner, ikoner, guidekort, knappar, CSS- och JS-länkar och
analysskriptet som de är; de är gemensamma för alla utbildningar.

`<slug>` är kort, med gemener och bindestreck, och beskriver flödet
(`personlig-assistent`, `skapa-assistent`, `transkribera-mote`).

## `<head>`

| Var | Byt till |
|---|---|
| `<title>` | `<Utbildningens namn> - Utbildning - Eneo.ai` |
| `meta name="description"` | 1–2 meningar om vad man lär sig, plus "N kapitel med M steg." |
| `og:title` | samma som `<title>` |
| `og:description` | samma som `description` |
| `og:url` | `https://eneo.ai/utbildning/<slug>.html` |
| `meta name="robots"` | låt stå kvar: `noindex, nofollow` (sidan är dold tills den godkänts) |

`og:image` pekar på sajtens gemensamma `https://eneo.ai/public/og-image.png`;
låt den stå kvar.

## Banner och app

| Var | Byt till |
|---|---|
| `<p class="ut-banner-label">…<b>Personlig assistent i Eneo</b>` | utbildningens namn |
| `<div id="ut-app" data-img-base="../public/images/utbildning/personlig-assistent/">` | `../public/images/utbildning/<slug>/` |

## Startsidan (`#ut-intro`)

| Var | Byt till |
|---|---|
| `<h1 id="ut-intro-title">` | utbildningens namn |
| `<p class="ut-lead">` | en mening om vad man gör, från vad till vad ("… från en budgetfil i Excel till en färdig rapport i Word.") |
| `<p class="ut-meta">` | `N kapitel · M steg · cirka X minuter` (räkna 30–40 s per steg) |
| guidekort 2, `<span>Fråga Personlig assistent</span>` | frågerutans platshållartext i det gränssnitt som utbildningen visar, eller låt stå om den är densamma |

## Videorutan (`.ut-intro-video`)

| Var | Byt till |
|---|---|
| `<p class="ut-video-eyebrow">` | `Video · N minuter · med speakerröst och textning` |
| `<h2 id="ut-video-title">` | låt stå ("Hellre titta? Se hela flödet som video") |
| `<p id="ut-video-desc">` | en mening om flödet, "utan att du behöver klicka" |
| `poster="../public/images/utbildning/personlig-assistent/steg-01.webp"` | `…/<slug>/steg-01.webp` |
| `<source src>`, `<track src>`, nedladdningslänk | `../public/video/utbildning/<slug>.mp4?v=1`, `…/<slug>.sv.vtt?v=1`, `(mp4, N MB)` |

## Videoläget (`#ut-player`)

Samma `<source>`, `<track>` och nedladdningslänk som i videorutan. Låt
`aria-label="Flödet i video, med speakerröst och textning"` stå.

Båda `<video>` ska ha ett textningsspår:

```html
<track kind="captions" src="../public/video/utbildning/<slug>.sv.vtt?v=1" srclang="sv" label="Svenska" default>
```

## Slutsidan (`#ut-done`)

| Var | Byt till |
|---|---|
| `<ul>` direkt under rubriken | 4–7 punkter: vad man har lärt sig, en handling per punkt, i du-form |
| `.ut-cta <p>` | `Drygt N minuter, med speakerröst och textning. Bra att visa för kollegor.` |

## Steg-datan

`<script type="application/json" id="ut-data">` fylls av
`bygg_utbildning.py --sida`. Redigera den inte för hand; ändra `steg.json`
och kör skriptet igen.

## Kontroll när sidan är klar

```bash
grep -n "personlig-assistent\|Personlig assistent" utbildning/<slug>.html
```

Inga träffar ska finnas kvar, utom om utbildningen faktiskt handlar om
Personlig assistent.
