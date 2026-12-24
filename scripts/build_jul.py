#!/usr/bin/env python3
"""Genererar Jul med Eneo: översiktssidan, en sida per klapp och delningsbilder.

Kör:  python3 scripts/build_jul.py /sökväg/till/eneo-ai-website [--no-images | --image=<id>]
  --no-images hoppar över delningsbilderna (då behövs varken Playwright eller Pillow).
  --image=<id> bygger bara delningsbilden för en klapp (eller "jul-med-eneo" för översikten).
  Utan flaggan krävs:  pip install playwright pillow && playwright install chromium

Förutsättning: menylänken "Jul med Eneo" (class="nav-jul") ska redan finnas i utbildningar.html,
eftersom sidhuvud, meny och sidfot hämtas därifrån.

Resultatet är vanliga statiska filer som sedan kan redigeras för hand:
  jul-med-eneo.html            översikten
  jul/<id>.html                en sida per klapp
  public/images/jul/<id>-<OG_VERSION>.png   delningsbild 1200×630 per sida
"""
import asyncio
import html
import re
import sys
from pathlib import Path
from urllib.parse import quote

repo = Path(sys.argv[1]).resolve()
YEAR = 2026
SITE = "https://eneo.ai/"
e = lambda s: html.escape(s, quote=False)
ea = lambda s: html.escape(s, quote=True)

# Varje klapp: nyaste överst. "points" är (rubrik, text); "terms" ger en ordlista i stället.
# Det finns ingen förplanerad kalender: "day" sätts till den dag i december då klappen läggs till.
GIFTS = [
    # Årets sista klapp: årssammanfattningen med låten "Går det i Eneo?". direct=True betyder att kortet
    # öppnar href på en gång: klappen har ingen egen sida i jul/ och ingen delningsbild i julstil.
    dict(id="aret-med-eneo", day=24, kind="Årskrönika", scene="aret", latest_label="Sista klappen",
         title="Året med Eneo 2026",
         lead="Årets sista klapp är en tillbakablick. Bläddra genom Eneos 2026 i 19 kort, med siffror, höjdpunkter och en helt egen jullåt i bakgrunden.",
         href="2026/", direct=True),
    # Lansering av de två första klickbara utbildningarna i gränssnittet som kommer med Eneo 2.4
    # (utbildning/personlig-assistent.html och utbildning/skapa-skill.html), den nya utbildningssidan
    # och guiden för den som vill bidra (skapa-utbildningar.html). Punkter med en tredje del (href)
    # får en länk i rubriken.
    dict(id="nya-utbildningar", day=22, kind="Utbildningar", scene="learn",
         title="Nya utbildningar",
         lead="Dagens klapp är två nya utbildningar i Eneos nya gränssnitt, som kommer med version 2.4, och en ny utbildningssida. Utbildningarna är också ett test av ett nytt sätt att lära: du klickar dig själv igenom ett riktigt arbetsflöde i din egen takt.",
         points_heading="Det här ingår",
         points=[
             ("Personlig assistent i Eneo", "Från en budgetfil i Excel till en färdig rapport i Word: analysera filen, skapa ett dokument med en graf, jämför med SKR:s ekonomirapport och exportera.",
              "utbildning/personlig-assistent.html"),
             ("Skapa en skill i Eneo", "Skapa en skill för klarspråk, koppla den till en assistent och testa den på en strategi i PDF.",
              "utbildning/skapa-skill.html"),
             ("Ett nytt koncept", "Klicka dig igenom stegen i din egen takt, eller titta på flödet som video med uppläst berättarröst och textning."),
             ("En ny utbildningssida", "Alla utbildningar samlas på en ny sida, som fylls på löpande. Där finns också snabbkursen AI på 10 minuter.",
              "utbildningar.html"),
             ("Bidra med egna utbildningar", "Konceptet är öppet för alla. Spela in ett flöde i Eneo, så hjälper Claude Code dig att göra en utbildning av det och föreslå den för eneo.ai.",
              "skapa-utbildningar.html"),
         ],
         href="utbildningar.html", link="Till utbildningarna", ext=False,
         secondary=("skapa-utbildningar.html", "Så skapar du en egen utbildning")),
    # Lansering av den långsiktiga sidan integrationer.html (under Använda Eneo i menyn).
    dict(id="integrera-med-eneo", day=21, kind="Ny sida", scene="integration",
         title="Integrera med Eneo",
         lead="Eneo är mer än chatt och assistenter. Med dagens klapp kommer du ett steg närmare att använda Eneo som den underliggande motorn för AI i era egna tjänster och system.",
         points=[
             ("Data in", "Kunskapskällor, integrationer och webbskrapning fyller på assistentens kunskap."),
             ("Aktuella uppgifter", "Med MCP kan assistenten fråga andra system just när frågan ställs."),
             ("Svar ut", "Via Eneos API och webbwidgeten svarar samma assistent i e-tjänster och på webbplatser."),
             ("Samma regler överallt", "Modeller, behörigheter och loggning sköts på ett ställe."),
         ],
         href="integrationer.html", link="Läs Integrera med Eneo", ext=False),
    # Önskelistan är en tillfällig klapp utan permanent hem: formuläret skickar till formulärtjänsten
    # (repot eneo-formular, formuläret jul-onskningar-2026, stänger 6 januari 2027). Se wish_html().
    dict(id="onska-av-tomten", day=15, kind="Önskelista",
         title="Vad önskar du dig i Eneo?",
         lead="Dagens klapp är din egen önskan. Tomten är nyfiken på vad du saknar i Eneo: skriv till honom, så lägger han önskan i säcken.",
         wishform=True, scene="santa"),
    dict(id="klistermarken", day=11, kind="Mallar",
         title="Klistermärken med Eneo",
         lead="Dagens klapp är fem mallar för klistermärken, som från och med i dag finns i Eneos grafiska profil. Ladda ned dem, beställ tryck och sätt dem på datorn eller termosen.",
         # Klistermärkena har sitt permanenta hem i den grafiska profilen (grafiskprofil/#klistermarken).
         # Klappen visar förhandsbilder med nedladdningslänkar: (fil, namn, alt-text, storlek).
         # Filerna ligger i public/images/klistermarken/, med en förhandsbild <fil>-liten.png bredvid.
         stickers_heading="Fem mallar att välja bland",
         stickers=[
             ("just-prompt-it", "Just prompt it!",
              "Klistermärke med texten Just prompt it! i blå och mörkblå skyltar ovanför ett sökfält med Eneos logotyp.", "1,2 MB"),
             ("ai-du-faktiskt-far-titta-in-i", "AI du faktiskt får titta in i",
              "Klistermärke med Eneos logotyp och texten AI du faktiskt får titta in i.", "1,2 MB"),
             ("min-ai-heter", "Min AI heter …",
              "Klistermärke med texten Min AI heter och en tom vit ruta att skriva ett namn i, mellan en kaffekopp med Eneos logotyp och en krukväxt.", "1,1 MB"),
             ("motet-hade-kunnat-vara-en-prompt", "Detta möte hade kunnat vara en prompt",
              "Klistermärke med en trött robot som vilar huvudet mot ett skrivbord och texten Detta möte hade kunnat vara en prompt.", "1,3 MB"),
             ("varning-plotslig-produktivitet", "Varning! Kan orsaka plötslig produktivitet",
              "Klistermärke med en glad robot vid en dator och texten Varning! Kan orsaka plötslig produktivitet.", "1,4 MB"),
         ],
         points_heading="Så beställer du tryck",
         points=[
             ("Ladda ned mallarna", "Ladda ned dem här ovanför eller i Eneos grafiska profil. Mallarna är PNG-bilder i hög upplösning. Det räcker gott till klistermärken på upp till cirka 15 centimeter."),
             ("Välj ett tryckeri", "Det finns flera tryckerier och webbtjänster som trycker klistermärken i små upplagor. Ofta går det att beställa paket från omkring 20–30 klistermärken."),
             ("Välj form", "Mallarna har vit bakgrund. Välj klistermärken som skärs ut efter motivet, eller en rak form med vit kant."),
         ],
         href="public/images/klistermarken/klistermarken-eneo.zip", link="Ladda ned alla fem (zip, 6 MB)", ext=False, download=True,
         secondary=("grafiskprofil/#klistermarken", "Klistermärkena i den grafiska profilen"),
         # Delningsbilden är ett av klistermärkena (1200×630, vit bakgrund), inte julens standardbild
         og_image=("public/images/klistermarken/delning-motet-hade-kunnat-vara-en-prompt.png",
                   "Klistermärke med en trött robot som vilar huvudet mot ett skrivbord och texten Detta möte hade kunnat vara en prompt.")),
    dict(id="ai-pa-10-minuter", day=2, kind="Utbildning",
         title="AI på 10 minuter",
         lead="Årets första klapp är en snabbkurs i AI för dig som arbetar i offentlig sektor. Fem korta kapitel, en kontrollfråga i varje och inga förkunskaper.",
         points=[
             ("Vad AI är och kan", "Sex grundförmågor och tre sätt att ha dem inkopplade, från assistent till AI-agent."),
             ("Var AI brister", "Åtta begränsningar att känna till, så att du vet när du ska granska lite extra."),
             ("Vad lagen säger", "EU:s AI-förordning och dess fyra risknivåer, förklarade på två minuter."),
             ("Rätt verktyg för rätt sak", "Tre sorters AI-verktyg, och vad du får mata in i vart och ett."),
         ],
         href="ai-pa-10-minuter.html", link="Starta snabbkursen", ext=False),
]
assert len({g["id"] for g in GIFTS}) == len(GIFTS)

# Förhandsbildernas höjd (bredd 720), så att sidan inte hoppar när de laddas
STICKER_H = {"just-prompt-it": 360, "ai-du-faktiskt-far-titta-in-i": 360, "min-ai-heter": 360,
             "motet-hade-kunnat-vara-en-prompt": 480, "varning-plotslig-produktivitet": 405}

# Versionen ingår i delningsbildernas filnamn. Höj den när bilderna ändras: Teams, LinkedIn och
# Slack sparar bilder efter adress och hämtar inte en ny bild med samma filnamn.
OG_VERSION = "v2"

OVERVIEW_TITLE = "Jul med Eneo - Eneo.ai"
OVERVIEW_DESC = ("Jul med Eneo: under december 2026 delade vi ut julklappar med guider, tips och roliga inslag "
                 "om Eneo och AI. Nu är alla klappar utdelade och går att öppna.")

# ── Julscener vid sidan av klappen (ren dekoration, egna illustrationer) ──
def tomte(x, y, hat="#c0504d", coat="#5b6b82"):
    return (f'<g transform="translate({x} {y})">'
            f'<ellipse cx="-8" cy="82" rx="8" ry="4" fill="#3b4658"/><ellipse cx="8" cy="82" rx="8" ry="4" fill="#3b4658"/>'
            f'<path d="M-19 80Q-22 40 0 34Q22 40 19 80Z" fill="{coat}"/>'
            f'<path d="M-15 42Q0 88 15 42Q0 32-15 42Z" fill="#dbe3ee"/>'
            f'<path d="M-21 44Q-6-24 8-42Q9-8 21 44Q0 33-21 44Z" fill="{hat}"/>'
            f'<circle cx="8" cy="-42" r="5" fill="#dbe3ee"/><circle cx="0" cy="43" r="5.5" fill="#e3a98c"/></g>')


def tree(x, y, k=1.0, colors=("#2f6f5e", "#37806c", "#3f8d77"), trunk="#7a5a3c", snow="#dbe3ee"):
    c1, c2, c3 = colors
    return (f'<g transform="translate({x} {y}) scale({k})">'
            f'<rect x="-8" y="232" width="16" height="36" rx="3" fill="{trunk}"/>'
            f'<path d="M0 104 70 244Q0 260-70 244Z" fill="{c1}"/>'
            f'<path d="M0 50 54 170Q0 184-54 170Z" fill="{c2}"/>'
            f'<path d="M0 0 40 96Q0 108-40 96Z" fill="{c3}"/>'
            f'<path d="M-40 96Q-20 104 0 99Q20 106 40 96Q20 102 0 95Q-20 100-40 96Z" fill="{snow}" opacity=".7"/>'
            f'<path d="M-54 170Q-27 180 0 174Q27 182 54 170Q27 177 0 169Q-27 175-54 170Z" fill="{snow}" opacity=".7"/></g>')


def forest():
    """Skogen bakom klappen: en ljus, avlägsen trädrad och en närmare, mörkare rad. Marken ligger vid y=300."""
    # Färgerna är CSS-variabler, så att skogen kan vara dag i ljust tema och natt i mörkt
    far = ("var(--jul-far-1)", "var(--jul-far-2)", "var(--jul-far-3)")
    mid = ("var(--jul-mid-1)", "var(--jul-mid-2)", "var(--jul-mid-3)")
    out = []
    # (x, skala) – avlägsna träd, jämnt utspridda med lite variation
    far_trees = [(20, .40), (84, .52), (150, .44), (214, .58), (290, .46), (356, .54), (430, .42), (498, .60), (570, .48),
                 (640, .56), (716, .44), (790, .62), (864, .46), (936, .54), (1008, .42), (1080, .58), (1150, .48),
                 (1222, .56), (1296, .44), (1366, .60), (1440, .46), (1510, .54), (1580, .42)]
    # Mönstret upprepas på båda sidor (x −1200 till 2800), så att breda skärmar får fler träd
    # i stället för en uppförstorad skog där topparna kapas. Mitten (x 0–1600) är oförändrad.
    wide = lambda trees: [(x + dx, k) for dx in (-1600, 0, 1600) for x, k in trees if -1240 < x + dx < 2840]
    for x, k in wide(far_trees):
        out.append(tree(x, 300 - 262 * k, k, far, "var(--jul-trunk-far)", "var(--jul-tree-snow)"))
    # närmare träd, glesare och större
    mid_trees = [(52, .70), (176, .84), (322, .66), (468, .90), (606, .72), (750, .86), (900, .68), (1044, .92),
                 (1186, .74), (1330, .88), (1474, .70), (1566, .80)]
    for x, k in wide(mid_trees):
        out.append(tree(x, 304 - 262 * k, k, mid, "var(--jul-trunk-mid)", "var(--jul-tree-snow)"))
    return ('<svg class="jul-forest-trees" viewBox="-1200 0 4000 310" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">'
            + ''.join(out).replace('fill="var(', 'style="fill:var(') + '</svg>')


# Snökullarnas överkant, som marken börjar med
SNOW_EDGE = ('<svg class="jul-snow-edge" viewBox="0 0 1600 60" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
             '<path d="M0 34Q200 4 420 26T860 22T1280 30T1600 16V60H0Z" style="fill:var(--jul-snow-back)"/>'
             '<path d="M0 46Q260 20 520 40T1040 34T1600 38V60H0Z" style="fill:var(--jul-snow)"/></svg>')


def lantern(x, y, gid):
    return (f'<g transform="translate({x} {y})">'
            f'<circle cx="0" cy="14" r="40" fill="url(#{gid})"/>'
            '<path d="M-7-6Q0-20 7-6" fill="none" stroke="#3b4658" stroke-width="2.5" stroke-linecap="round"/>'
            '<path d="M-11 0 0-8 11 0Z" fill="#3b4658"/><rect x="-10" y="0" width="20" height="26" rx="3" fill="#3b4658"/>'
            '<rect x="-6" y="4" width="12" height="18" rx="2" fill="#f6d58a"/><rect x="-12" y="26" width="24" height="4" rx="2" fill="#3b4658"/></g>')


def parcel(x, y, w, h, color, ribbon="#e9b44c"):
    return (f'<g transform="translate({x} {y})"><rect width="{w}" height="{h}" rx="3" fill="{color}"/>'
            f'<path d="M{w/2} 0V{h}M0 {h*0.45}H{w}" stroke="{ribbon}" stroke-width="4"/>'
            f'<path d="M{w/2} 0c-5-9-13-7-12-2s7 4 12 2ZM{w/2} 0c5-9 13-7 12-2s-7 4-12 2Z" fill="{ribbon}"/></g>')


def star4(x, y, r=5, o=0.8):
    q = r * 0.28
    return f'<path d="M{x} {y-r}l{q} {r-q} {r-q} {q}-{r-q} {q}-{q} {r-q}-{q}-{r-q}-{r-q}-{q} {r-q}-{q}Z" fill="#e9b44c" opacity="{o}"/>'


def glow(gid):
    return (f'<defs><radialGradient id="{gid}"><stop offset="0" stop-color="#f6d58a" stop-opacity=".5"/>'
            '<stop offset="1" stop-color="#f6d58a" stop-opacity="0"/></radialGradient></defs>')


GROUND = '<ellipse cx="110" cy="{y}" rx="106" ry="15" fill="#c9d6e6" opacity=".45"/>'

SNOWMAN = ('<path d="M-26 492-46 478M26 492 46 476" stroke="#7a5a3c" stroke-width="3" stroke-linecap="round"/>'
           '<circle cx="0" cy="530" r="34" fill="#dbe3ee" stroke="#b9c7d9" stroke-width="1.5"/>'
           '<circle cx="0" cy="482" r="24" fill="#dbe3ee" stroke="#b9c7d9" stroke-width="1.5"/>'
           '<path d="M-22 498Q0 510 22 498L20 506Q0 517-20 506Z" fill="#c0504d"/><path d="M12 506l6 22h-10Z" fill="#c0504d"/>'
           '<path d="M-21 462H21L16 440H-16Z" fill="#3b4658"/><rect x="-26" y="460" width="52" height="6" rx="3" fill="#3b4658"/>'
           '<circle cx="-8" cy="478" r="2.5" fill="#3b4658"/><circle cx="8" cy="478" r="2.5" fill="#3b4658"/>'
           '<path d="M0 484l16 4-16 3Z" fill="#e08a4a"/>'
           '<circle cx="0" cy="520" r="2.5" fill="#3b4658"/><circle cx="0" cy="534" r="2.5" fill="#3b4658"/>')

# Vänster: gran, klappar, tomte, snögubbe och lykta i en och samma scen
SCENE_LEFT = ('<svg viewBox="0 0 220 340" aria-hidden="true" focusable="false">' + glow("jul-glow-l")
              + star4(24, 70, 6, 0.7) + star4(196, 120, 4, 0.55) + star4(40, 176, 3.5, 0.5)
              + GROUND.format(y=318) + tree(112, 46) +
              '<path d="m112 22 4.4 9 9.9 1.4-7.2 7 1.7 9.8-8.8-4.7-8.8 4.7 1.7-9.8-7.2-7 9.9-1.4Z" fill="#e9b44c"/>'
              '<circle cx="98" cy="120" r="4.5" fill="#e9b44c"/><circle cx="128" cy="178" r="4.5" fill="#c0504d"/>'
              '<circle cx="90" cy="196" r="4.5" fill="#e9b44c"/><circle cx="140" cy="250" r="4.5" fill="#e9b44c"/>'
              '<circle cx="112" cy="232" r="4.5" fill="#c0504d"/><circle cx="150" cy="276" r="4.5" fill="#c0504d"/>'
              + parcel(126, 290, 28, 24, "#0d64b3") + parcel(100, 298, 22, 16, "#a8544f", "#dbe3ee")
              + tomte(190, 232)
              + f'<g transform="translate(38 316) scale(.6) translate(0 -564)">{SNOWMAN}</g>'
              + lantern(80, 286, "jul-glow-l")
              + '</svg>')

# Höger: släde, klappar och tomte
SCENE_RIGHT = ('<svg viewBox="0 0 220 340" aria-hidden="true" focusable="false">'
               + star4(40, 70, 5, 0.65) + star4(120, 40, 3.5, 0.5) + star4(196, 96, 4.5, 0.6)
               + GROUND.format(y=318) + tree(168, 150, 0.6) + tomte(34, 232, hat="#a8544f", coat="#4f6b62") +
               '<g transform="translate(70 242)">'
               '<path d="M-4 44C-24 44-24 72 0 72H126" fill="none" stroke="#7a5a3c" stroke-width="5" stroke-linecap="round"/>'
               '<path d="M22 72V52M104 72V52" stroke="#7a5a3c" stroke-width="5" stroke-linecap="round"/>'
               '<path d="M4 54Q6 30 30 30H98V10Q124 8 124 34V54Z" fill="#a8544f"/>'
               '<rect x="26" y="0" width="36" height="30" rx="3" fill="#0d64b3"/><path d="M44 0V30M26 14H62" stroke="#e9b44c" stroke-width="5"/>'
               '<rect x="64" y="10" width="28" height="20" rx="3" fill="#37806c"/><path d="M78 10V30" stroke="#dbe3ee" stroke-width="4"/>'
               '<path d="M44 0C38-10 28-8 30-2s8 4 14 2ZM44 0C50-10 60-8 58-2s-8 4-14 2Z" fill="#e9b44c"/>'
               '</g></svg>')

# Tomten på sin kälke, på väg ut ur bild till höger. Vid skärmkanten syns kälkens bakdel,
# tomtens rygg, hårsvallet och luvan som fladdrar bakåt.
SLED = ('<svg class="jul-sled" viewBox="0 0 200 130" aria-hidden="true" focusable="false">'
        '<path d="M10 113H150C178 113 178 84 158 84" fill="none" stroke="#c98f1f" stroke-width="5" stroke-linecap="round"/>'
        '<path d="M40 113V95M132 113V95" stroke="#c98f1f" stroke-width="5" stroke-linecap="round"/>'
        # säcken med klappar längst fram
        '<rect x="112" y="30" width="18" height="16" rx="2" fill="#0d64b3"/><path d="M121 30V46" stroke="#e9b44c" stroke-width="3"/>'
        '<path d="M94 78Q88 46 114 42Q140 46 138 78Z" fill="#8a6748"/><path d="M104 46Q114 40 126 46" fill="none" stroke="#6b4f37" stroke-width="3" stroke-linecap="round"/>'
        # jultomtens röda rock, vit krage och arm med vante
        '<g class="jul-rider"><path d="M40 80Q36 44 62 40Q88 42 90 80Z" fill="#c0504d"/>'
        '<path d="M48 44Q62 36 78 44Q64 52 48 44Z" fill="#e8edf4" stroke="#b9c7d9" stroke-width="1"/>'
        '<path d="M70 56Q90 58 104 68" fill="none" stroke="#a8433f" stroke-width="9" stroke-linecap="round"/>'
        '<circle cx="107" cy="70" r="6" fill="#2b3340"/></g>'
        # kälkens gröna korg med högt ryggstöd och guldkant
        '<path d="M18 97V58Q18 44 32 46V74H142Q162 74 166 97Z" fill="#2f6f5e"/>'
        '<path d="M22 86H160" stroke="#e9b44c" stroke-width="3" stroke-linecap="round"/>'
        '<g class="jul-rider">'
        # ansikte, skägg och näsa (hamnar utanför bild)
        '<circle cx="66" cy="30" r="13" fill="#e3a98c"/>'
        '<path d="M70 34Q90 40 82 64Q66 58 64 40Z" fill="#e8edf4" stroke="#b9c7d9" stroke-width="1"/><circle cx="79" cy="31" r="4" fill="#dd9a7c"/>'
        # hårsvall över bakhuvudet och ner i nacken
        '<ellipse cx="58" cy="32" rx="13" ry="15" fill="#e8edf4"/>'
        '<path d="M56 22Q40 26 38 40Q36 50 44 56Q46 46 54 44Q60 40 60 30Z" fill="#e8edf4"/>'
        '<path d="M44 36Q34 40 34 50Q40 48 46 50Z" fill="#e8edf4"/>'
        # luvan med vit kant och tofs som fladdrar bakåt
        '<path d="M50 26Q58 0 82 22Q66 16 50 26Z" fill="#c0504d"/>'
        '<path d="M62 8Q40-4 20 16Q40 10 56 20Z" fill="#c0504d"/><circle cx="18" cy="17" r="6" fill="#e8edf4" stroke="#b9c7d9" stroke-width="1"/>'
        '<path d="M49 27Q66 16 83 23" fill="none" stroke="#e8edf4" stroke-width="6" stroke-linecap="round"/>'
        '</g></svg>')

# Jultomten stående bredvid kälken (visas när man klickar på honom): röd rock med vit kant,
# svart bälte med guldspänne, stövlar, yvigt skägg och luva. Han vinkar med ena handen.
SANTA_STANDING = ('<svg class="jul-santa-standing" id="jul-santa-standing" viewBox="-36 -62 72 150" aria-hidden="true" focusable="false">'
                  # stövlar och ben
                  '<path d="M-16 66H-3V80H-20Q-22 74-16 72Z" fill="#2b3340"/><path d="M16 66H3V80H20Q22 74 16 72Z" fill="#2b3340"/>'
                  # armar: en nedåt, en som vinkar
                  '<path d="M-17 26Q-28 34-26 48" fill="none" stroke="#a8433f" stroke-width="10" stroke-linecap="round"/><circle cx="-26" cy="51" r="6" fill="#2b3340"/>'
                  '<path d="M17 26Q28 20 29 4" fill="none" stroke="#a8433f" stroke-width="10" stroke-linecap="round"/>'
                  '<rect x="23" y="-2" width="12" height="6" rx="3" fill="#e8edf4" stroke="#b9c7d9" stroke-width="1"/><circle cx="29" cy="-8" r="6.5" fill="#2b3340"/>'
                  # rock med vit knäppning och fåll, bälte med spänne
                  '<path d="M-21 68Q-25 18 0 14Q25 18 21 68Z" fill="#c0504d"/>'
                  '<rect x="-3.5" y="18" width="7" height="48" fill="#e8edf4"/>'
                  '<rect x="-23" y="62" width="46" height="9" rx="4.5" fill="#e8edf4" stroke="#b9c7d9" stroke-width="1"/>'
                  '<rect x="-22" y="42" width="44" height="8" fill="#2b3340"/><rect x="-6" y="40.5" width="12" height="11" rx="2" fill="none" stroke="#e9b44c" stroke-width="2.5"/>'
                  # huvud, skägg, mustasch, näsa och ögon
                  '<circle cx="0" cy="0" r="14" fill="#e3a98c"/>'
                  '<path d="M-15-1Q-19 28 0 36Q19 28 15-1Q9 8 0 6Q-9 8-15-1Z" fill="#e8edf4" stroke="#b9c7d9" stroke-width="1"/>'
                  '<path d="M0 6Q-6 2-11 6Q-6 12 0 8Q6 12 11 6Q6 2 0 6Z" fill="#f6f8fb" stroke="#b9c7d9" stroke-width=".8"/>'
                  '<circle cx="0" cy="3" r="3.8" fill="#dd9a7c"/><circle cx="-5.5" cy="-3" r="1.6" fill="#2b3340"/><circle cx="5.5" cy="-3" r="1.6" fill="#2b3340"/>'
                  # luva med vit kant och tofs
                  '<path d="M-14-9Q-12-36 6-38Q24-36 28-12Q20-24 12-20Q15-13 14-9Z" fill="#c0504d"/>'
                  '<rect x="-17" y="-14" width="34" height="9" rx="4.5" fill="#e8edf4" stroke="#b9c7d9" stroke-width="1"/>'
                  '<circle cx="28" cy="-10" r="5.5" fill="#e8edf4" stroke="#b9c7d9" stroke-width="1"/>'
                  '</svg>')

# Önskelistans tomte: porträtt med läsglasögon och huvudet på sned. Minen styrs av data-mood på
# omgivande .wish-santa (se jul-med-eneo.css): nyfiken (curious), misstänksam med förstoringsglas
# under Grinch-kontrollen (checking) och glad när önskan har kommit fram (happy).
SANTA_CURIOUS = ('<svg class="wish-santa-art" viewBox="-80 -92 170 184" aria-hidden="true" focusable="false">'
                 # axlar: röd rock med vit pälskant
                 '<path d="M-66 92Q-64 44-30 34H30Q64 44 66 92Z" fill="#c0504d"/>'
                 '<path d="M-6 40H6V92H-6Z" fill="#e8edf4"/>'
                 '<g class="wish-santa-head">'
                 # öron, ansikte och kinder
                 '<circle cx="-31" cy="-6" r="7" fill="#dd9a7c"/><circle cx="31" cy="-6" r="7" fill="#dd9a7c"/>'
                 '<circle cx="0" cy="-8" r="31" fill="#e3a98c"/>'
                 '<circle cx="-19" cy="4" r="6.5" fill="#e07a6e" opacity=".45"/><circle cx="19" cy="4" r="6.5" fill="#e07a6e" opacity=".45"/>'
                 # yvigt skägg
                 '<path d="M-35-6Q-48 44-18 66Q0 78 18 66Q48 44 35-6Q26 14 0 12Q-26 14-35-6Z" fill="#e8edf4" stroke="#b9c7d9" stroke-width="1.2"/>'
                 '<path d="M-24 34Q-20 48-8 54M24 34Q20 48 8 54M0 40V60" fill="none" stroke="#cfd9e6" stroke-width="2" stroke-linecap="round"/>'
                 # mun: ett litet snett leende när han undrar, rak när han är misstänksam, ett leende när han är glad
                 '<path class="wish-mood-curious" d="M-7 21Q-1 26.5 7 19" fill="none" stroke="#8a3b36" stroke-width="2.8" stroke-linecap="round"/>'
                 '<path class="wish-mood-checking" d="M-6 23Q0 21.5 6 23" fill="none" stroke="#8a3b36" stroke-width="2.8" stroke-linecap="round"/>'
                 '<path class="wish-mood-happy" d="M-9 20Q0 30 9 20Q0 25-9 20Z" fill="#8a3b36" stroke="#8a3b36" stroke-width="2" stroke-linejoin="round"/>'
                 # mustasch och näsa
                 '<path d="M0 10Q-11 1-24 9Q-13 20 0 14Q13 20 24 9Q11 1 0 10Z" fill="#f6f8fb" stroke="#b9c7d9" stroke-width="1"/>'
                 '<circle cx="0" cy="5" r="6.5" fill="#dd9a7c"/>'
                 # ögon: öppna (nyfiken), kisande (misstänksam), glada bågar
                 '<g class="wish-mood-curious"><circle cx="-11" cy="-11" r="3.4" fill="#2b3340"/><circle cx="11" cy="-11" r="3.4" fill="#2b3340"/>'
                 '<circle cx="-10" cy="-12.2" r="1.1" fill="#fff"/><circle cx="12" cy="-12.2" r="1.1" fill="#fff"/></g>'
                 '<g class="wish-mood-checking"><path d="M-15-11H-7M7-11H15" stroke="#2b3340" stroke-width="3" stroke-linecap="round"/></g>'
                 '<g class="wish-mood-happy"><path d="M-15-10Q-11-16-7-10M7-10Q11-16 15-10" fill="none" stroke="#2b3340" stroke-width="2.6" stroke-linecap="round"/></g>'
                 # ögonbryn: ett höjt när han undrar, båda neddragna när han är misstänksam
                 '<path class="wish-mood-curious" d="M-19-23Q-12-30-4-24M5-19Q12-21 19-18" fill="none" stroke="#e8edf4" stroke-width="4.5" stroke-linecap="round"/>'
                 '<path class="wish-mood-checking" d="M-19-22Q-11-20-4-16M4-16Q11-20 19-22" fill="none" stroke="#e8edf4" stroke-width="4.5" stroke-linecap="round"/>'
                 '<path class="wish-mood-happy" d="M-19-21Q-12-26-4-22M4-22Q12-26 19-21" fill="none" stroke="#e8edf4" stroke-width="4.5" stroke-linecap="round"/>'
                 # läsglasögon
                 '<g fill="rgba(255,255,255,.18)" stroke="#c98f1f" stroke-width="2"><circle cx="-11" cy="-11" r="8.5"/><circle cx="11" cy="-11" r="8.5"/></g>'
                 '<path d="M-2.5-12Q0-14 2.5-12" fill="none" stroke="#c98f1f" stroke-width="2"/>'
                 # luva med vit kant och tofs som hänger åt sidan
                 '<path d="M-33-26Q-30-66 4-70Q38-68 52-32Q42-48 28-42Q32-34 33-26Z" fill="#c0504d"/>'
                 '<path d="M-8-62Q4-56 2-44" fill="none" stroke="#a8433f" stroke-width="2" stroke-linecap="round" opacity=".6"/>'
                 '<rect x="-38" y="-33" width="76" height="15" rx="7.5" fill="#e8edf4" stroke="#b9c7d9" stroke-width="1"/>'
                 '<circle cx="53" cy="-30" r="8.5" fill="#e8edf4" stroke="#b9c7d9" stroke-width="1"/>'
                 '</g>'
                 # förstoringsglaset (bara under Grinch-kontrollen)
                 '<g class="wish-mood-checking wish-magnifier">'
                 '<path d="M44 62 58 34" stroke="#7a5a3c" stroke-width="7" stroke-linecap="round"/>'
                 '<circle cx="64" cy="20" r="17" fill="rgba(214,236,252,.55)" stroke="#c98f1f" stroke-width="4.5"/>'
                 '<path d="M55 12Q60 6 67 7" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round" opacity=".8"/>'
                 '<circle cx="44" cy="64" r="9" fill="#2b3340"/></g>'
                 '</svg>')

# Frimärket i brevets hörn: en liten gran på ett tandat frimärke
STAMP = ('<svg class="wish-stamp" viewBox="0 0 64 76" aria-hidden="true" focusable="false">'
         '<path d="M4 0h56a4 4 0 0 0 4 4v68a4 4 0 0 0-4 4H4a4 4 0 0 0-4-4V4a4 4 0 0 0 4-4Z" fill="#fff" stroke="#d8c7a6" stroke-width="1.5" stroke-dasharray="3 3"/>'
         '<rect x="8" y="8" width="48" height="60" rx="2" fill="#c0504d"/>'
         '<path d="M32 16 46 42H38L48 58H16L26 42H18Z" fill="#2f6f5e"/><rect x="29" y="58" width="6" height="5" fill="#7a5a3c"/>'
         '<path d="m32 11 1.8 3.7 4 .6-2.9 2.8.7 4-3.6-1.9-3.6 1.9.7-4-2.9-2.8 4-.6Z" fill="#e9b44c"/></svg>')

# Formulärtjänstens adress för önskelistan. På localhost använder skriptet den lokala tjänsten
# (js/jul-onskelista.js); för att testa lokalt, lägg tillfälligt till http://localhost:8081 i
# connect-src i WISH_CSP – men publicera aldrig CSP:n med localhost kvar.
WISH_API = "https://formular.sundsvall.dev/api/v1/forms/jul-onskningar-2026"
WISH_API_LOCAL = "http://localhost:8081/api/v1/forms/jul-onskningar-2026"
WISH_CSP = ("default-src 'self'; script-src 'self' https://analytics.eneo.ai; "
            "connect-src 'self' https://analytics.eneo.ai https://formular.sundsvall.dev; "
            "style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; frame-src 'none'; "
            "object-src 'none'; base-uri 'self'; form-action 'none'")


def wish_html():
    """Önskelistans innehåll: tomten med pratbubbla och brevet till honom (js/jul-onskelista.js)."""
    return f"""                        <div class="wish" id="wish">
                            <div class="wish-santa" id="wish-santa" data-mood="curious">
                                {SANTA_CURIOUS}
                                <div class="wish-bubble">
                                    <p class="wish-bubble-name" aria-hidden="true">Tomten</p>
                                    <div class="wish-say" id="wish-say" role="status" aria-atomic="true">
                                        <p>Ho ho … nämen hej! Jag har hört att du använder Eneo, och nu är jag så nyfiken att skägget kliar.</p>
                                        <p>Vad önskar du dig? En assistent som kan något nytt? En knapp du saknar? Något som borde gå fortare? Skriv till mig, så lägger jag önskan i säcken.</p>
                                    </div>
                                    <p class="wish-tries" id="wish-tries" aria-hidden="true" hidden></p>
                                </div>
                            </div>

                            <noscript><p class="wish-noscript">Tomtens brevlåda behöver JavaScript för att ta emot önskningar. Slå på JavaScript i webbläsaren och ladda om sidan.</p></noscript>

                            <form class="wish-letter" id="wish-form" novalidate data-api="{WISH_API}" data-api-local="{WISH_API_LOCAL}">
                                {STAMP}
                                <label class="wish-greeting" for="wish-text">Kära tomten, jag önskar mig&nbsp;…</label>
                                <textarea id="wish-text" name="wish" rows="6" required maxlength="500" aria-describedby="wish-hint" placeholder="… att Eneo kunde …"></textarea>
                                <p class="wish-hint" id="wish-hint">Skriv inte ditt namn eller något annat som pekar ut en person. Högst 500 tecken. <span class="wish-count" id="wish-count" aria-hidden="true"></span></p>
                                <!-- Honungsfält: dolt för människor, fylls bara i av robotar -->
                                <div class="wish-honey" aria-hidden="true">
                                    <label for="wish-website">Lämna tomt</label>
                                    <input id="wish-website" name="website" tabindex="-1" autocomplete="off">
                                </div>
                                <p class="wish-signature" aria-hidden="true">God jul! / En Eneo-vän</p>
                                <div class="wish-actions">
                                    <button type="submit" class="gift-btn wish-send" id="wish-send">Lägg önskan i säcken</button>
                                    <button type="button" class="gift-btn gift-btn-secondary wish-again" id="wish-again" hidden>Skriv en önskan till</button>
                                </div>
                            </form>

                            <p class="wish-privacy">Vi sparar bara själva önskan, inte vem som skickat den.</p>
                        </div>"""


# Kälkens spår i snön: slingrar sig tvärs över hela sidan, nedanför illustrationerna
TRACK_PATH = "M0 34C90 8 170 92 300 74S470 6 600 40S800 108 900 78S970 56 1000 60"
TRACKS = ('<svg class="jul-tracks-lines" viewBox="0 0 1000 120" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
          f'<path d="{TRACK_PATH}" vector-effect="non-scaling-stroke"/>'
          f'<path d="{TRACK_PATH}" transform="translate(0 10)" vector-effect="non-scaling-stroke"/></svg>')


# ── Sidmall: sidhuvud, meny och sidfot hämtas från en befintlig sida ──
template = (repo / "utbildningar.html").read_text(encoding="utf-8")
head_end = template.index('<main id="main-content">')
main_end = template.index("</main>") + len("</main>")
TOP, BOTTOM = template[:head_end], template[main_end:]
# Mallens egen titel och beskrivning läses ur sidan, så att utbildningssidan kan ändras fritt
OLD_TITLE = re.search(r"<title>(.*?)</title>", TOP).group(1)
OLD_DESC = re.search(r'<meta name="description" content="([^"]*)"', TOP).group(1)
assert TOP.count(OLD_TITLE) == 2 and TOP.count(OLD_DESC) == 2
assert 'class="nav-jul"' in TOP, "menylänken Jul med Eneo saknas i mallen"


def shell(title, desc, url, image, image_alt, prefix):
    """Returnerar (top, bottom) för en sida. prefix är '' eller '../'."""
    top = TOP.replace(OLD_TITLE, ea(title)).replace(OLD_DESC, ea(desc))
    top = top.replace("https://eneo.ai/utbildningar.html", SITE + url)
    top = top.replace('content="https://eneo.ai/public/og-image.png"', f'content="{SITE}{image}"')
    top = top.replace('<meta property="og:image:alt" content="Eneo AI" />',
                      f'<meta property="og:image:alt" content="{ea(image_alt)}" />')
    top = re.sub(r'<link rel="stylesheet" href="css/pages/utbildningar\.css\?v=\d+">',
                 '<link rel="stylesheet" href="css/pages/jul-med-eneo.css?v=17">', top)
    top = top.replace('<a href="utbildningar.html" class="nav-active">', '<a href="utbildningar.html">')
    top = top.replace('<a href="jul-med-eneo.html" class="nav-jul">',
                      '<a href="jul-med-eneo.html" class="nav-jul nav-active" aria-current="page">', 1)
    # Mobilmenyns länk (den som återstår) markeras också som aktuell sida
    top = top.replace('<a href="jul-med-eneo.html" class="nav-jul">',
                      '<a href="jul-med-eneo.html" class="nav-jul" aria-current="page">', 1)
    bottom = BOTTOM.replace('<script src="js/main.js?v=7"></script>',
                            '<script src="js/main.js?v=7"></script>\n    <script src="js/jul-med-eneo.js?v=5"></script>')
    assert "jul-med-eneo.css" in top and top.count("nav-active") == 1 and "jul-med-eneo.js" in bottom
    assert f'{SITE}{image}' in top and ea(image_alt) in top
    if prefix:
        fix = lambda s: re.sub(r'(href|src)="(?!https?:|mailto:|#|\.\./|data:)([^"]+)"', rf'\1="{prefix}\2"', s)
        top, bottom = fix(top), fix(bottom)
    return top, bottom


def local(href, prefix):
    return href if href.startswith(("http", "mailto:")) else prefix + href


def link_html(cls, href, text, ext, prefix="", download=False):
    if download:
        return f'<a class="{cls}" href="{ea(local(href, prefix))}" download>{e(text)}</a>'
    if ext:
        return (f'<a class="{cls}" href="{ea(href)}" target="_blank" rel="noopener">{e(text)}'
                f'<span class="sr-only"> (öppnas i ny flik)</span></a>')
    return f'<a class="{cls}" href="{ea(local(href, prefix))}">{e(text)}</a>'


def lightbox_html(g):
    """Förhandsvisning av en mall i en modal (öppnas av js/jul-med-eneo.js). Bara för klappar med mallar."""
    if "stickers" not in g:
        return ""
    return """                <!-- Förhandsvisning av en mall. Utan JavaScript öppnar bildlänken originalbilden direkt. -->
                <dialog class="gift-lightbox" id="gift-lightbox" aria-labelledby="gift-lightbox-title">
                    <div class="gift-lightbox-head">
                        <h2 class="gift-lightbox-title" id="gift-lightbox-title"></h2>
                        <button type="button" class="gift-lightbox-close" data-lightbox-close aria-label="Stäng förhandsvisningen"><span aria-hidden="true">×</span></button>
                    </div>
                    <div class="gift-lightbox-frame"><img class="gift-lightbox-img" alt=""></div>
                    <a class="gift-sticker-dl gift-lightbox-dl" download><span>Ladda ned<span class="sr-only gift-lightbox-dl-name"></span> PNG, <span class="gift-lightbox-dl-size"></span></span></a>
                </dialog>
"""


def secondary_html(g):
    """En andra, mindre framträdande knapp bredvid huvudknappen (valfri)."""
    if "secondary" not in g:
        return ""
    href, text = g["secondary"]
    return f'                            {link_html("gift-btn gift-btn-secondary", href, text, False, "../")}\n'


# ── Översikten ──
def parcel_body(v):
    """Ett illustrerat paket i en ruta på 120×100 (botten vid y=88). Fem varianter."""
    bow = lambda x, y, c: f'<path d="M{x} {y}c-7-13-19-10-17-3s10 6 17 3ZM{x} {y}c7-13 19-10 17-3s-10 6-17 3Z" fill="{c}"/><circle cx="{x}" cy="{y}" r="4" fill="{c}"/>'
    if v == 0:    # blått paket med lock och guldband
        return ('<rect x="30" y="38" width="60" height="50" rx="4" fill="#0d64b3"/><rect x="26" y="30" width="68" height="14" rx="4" fill="#2a86d8"/>'
                '<path d="M60 30V88" stroke="#e9b44c" stroke-width="8"/>' + bow(60, 30, "#e9b44c"))
    if v == 1:    # brett rött paket med vitt band
        return ('<rect x="18" y="48" width="84" height="40" rx="4" fill="#c0504d"/>'
                '<path d="M60 48V88M18 67H102" stroke="#f4f7fb" stroke-width="7"/>' + bow(60, 48, "#f4f7fb"))
    if v == 2:    # två gröna paket på varandra
        return ('<rect x="22" y="56" width="76" height="32" rx="4" fill="#2f8f72"/><path d="M60 56V88" stroke="#e9b44c" stroke-width="7"/>'
                '<rect x="38" y="28" width="44" height="28" rx="4" fill="#4fb394"/><path d="M60 28V56" stroke="#e9b44c" stroke-width="7"/>'
                + bow(60, 28, "#e9b44c"))
    if v == 3:    # högt guldfärgat paket med rött band
        return ('<rect x="36" y="24" width="48" height="64" rx="4" fill="#e9b44c"/>'
                '<path d="M60 24V88M36 52H84" stroke="#c0504d" stroke-width="7"/>' + bow(60, 24, "#c0504d"))
    # ett rött och ett blått paket bredvid varandra
    return ('<rect x="14" y="56" width="40" height="32" rx="4" fill="#c0504d"/><path d="M34 56V88" stroke="#e9b44c" stroke-width="6"/>' + bow(34, 56, "#e9b44c")
            + '<rect x="52" y="38" width="50" height="50" rx="4" fill="#0d64b3"/><path d="M77 38V88M52 60H102" stroke="#f4f7fb" stroke-width="6"/>' + bow(77, 38, "#f4f7fb"))


# Ljusa, glada vinterhimlar för klappkortens små scener: (himmel, ljusare ton nedtill)
SCENE_SKIES = [("#a9d8f5", "#d6eefc"), ("#b5e6cf", "#dcf5e9"), ("#fbc9c4", "#fde6e2"), ("#fbdc93", "#fdf0cc"), ("#cfc8f4", "#e8e4fb")]


def santa_portrait():
    """Önskelistans tomte (SANTA_CURIOUS, samma som på klappsidan) utan yttre <svg>, för klappkortets scen.
    Minen styrs med CSS: i kortet visas bara den nyfikna (se .gift-scene-santa i jul-med-eneo.css)."""
    return re.search(r'<svg[^>]*>(.*)</svg>', SANTA_CURIOUS, re.S).group(1)


def letter(x, y, rot):
    """Ett litet önskebrev (kuvert med rött sigill), 22×15, för integrationsscenen."""
    return (f'<g transform="translate({x} {y}) rotate({rot})"><rect width="22" height="15" rx="2" fill="#fff" stroke="#b8c7da" stroke-width="1"/>'
            '<path d="M1 1.5 11 9 21 1.5" fill="none" stroke="#b8c7da" stroke-width="1.2"/><circle cx="11" cy="9" r="2.6" fill="#c0504d"/></g>')


def mini_parcel(x, y, color, ribbon="#e9b44c"):
    """En liten klapp på väg ut (12×10) med en rosett i samma skala."""
    return (f'<g transform="translate({x} {y})"><rect width="12" height="10" rx="1.5" fill="{color}"/>'
            f'<path d="M6 0V10M0 4.5H12" stroke="{ribbon}" stroke-width="2"/>'
            f'<path d="M6 0c-2.5-4.5-6.5-3.5-6-1s3.5 2 6 1ZM6 0c2.5-4.5 6.5-3.5 6-1s-3.5 2-6 1Z" fill="{ribbon}"/></g>')

def house(x, y, roof="#a8544f"):
    """Ett litet hus med snö på taket, skorsten och tänt fönster. (x, y) = husets nedre vänstra hörn."""
    return (f'<g transform="translate({x} {y})"><rect x="18" y="-34" width="5" height="10" fill="#7a5a3c"/>'
            '<rect x="0" y="-20" width="30" height="20" rx="1.5" fill="#f3dfb8"/>'
            f'<path d="M-3-19 15-33 33-19Z" fill="{roof}"/><path d="M-3-19 15-33 33-19 31-17 15-29-1-17Z" fill="#fff"/>'
            '<rect x="6" y="-14" width="7" height="7" rx="1" fill="#f6d58a"/><rect x="18" y="-12" width="7" height="12" rx="1" fill="#7a5a3c"/></g>')


def checklist_board(x, y):
    """En liten tavla på stativ med tre steg: två avbockade och det tredje markerat med den orange
    klickramen och en muspekare, som i de klickbara utbildningarna. (x, y) = tavlans övre vänstra hörn (88×66)."""
    check = lambda cy: (f'<circle cx="12" cy="{cy}" r="5.5" fill="#2f8f72"/>'
                        f'<path d="M9.4 {cy}l1.8 1.8 3.4-3.6" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')
    row = lambda cy, w: f'<path d="M23 {cy}H{23 + w}" stroke="#9fb3cc" stroke-width="3" stroke-linecap="round"/>'
    return (f'<g transform="translate({x} {y})">'
            '<path d="M18 64 10 92M70 64 78 92M44 64V88" stroke="#7a5a3c" stroke-width="3.2" stroke-linecap="round"/>'
            '<rect x="0" y="0" width="88" height="66" rx="5" fill="#fff" stroke="#8a6a45" stroke-width="3"/>'
            + check(15) + row(15, 46) + check(31) + row(31, 38)
            + '<circle cx="12" cy="47" r="5" fill="none" stroke="#b8c7da" stroke-width="1.6"/>' + row(47, 42)
            # orange klickram runt det tredje steget och en muspekare på väg dit
            + '<rect x="4" y="38" width="72" height="18" rx="3" fill="none" stroke="#e8772e" stroke-width="2.2"/>'
            '<path d="M58 50l0 13 3.4-3.2 2.6 5.4 2.4-1.1-2.6-5.4 4.6-.2Z" fill="#14213a" stroke="#fff" stroke-width="1.1" stroke-linejoin="round"/>'
            '</g>')


def story_card(x, y):
    """Ett kort ur Året med Eneo (78×112): förloppsrad, 2026 och staplar. (x, y) = övre vänstra hörnet."""
    seg = ''.join(f'<rect x="{7 + n * 13.2:.1f}" y="7" width="11" height="2.4" rx="1.2" fill="#fff" opacity="{1 if n < 2 else .35}"/>' for n in range(5))
    bars = ''.join(f'<rect x="{8 + n * 9}" y="{101 - h}" width="6.6" height="{h}" rx="1.4" fill="{"#38bdf8" if n == 5 else "#1a7ad4"}"/>'
                   for n, h in enumerate((13, 10, 20, 22, 32, 42, 34)))
    text = lambda ty, size, fill, t: (f'<text x="8" y="{ty}" style="font-family:\'Plus Jakarta Sans\',sans-serif;font-weight:800;'
                                      f'font-size:{size}px;letter-spacing:-.03em;fill:{fill}">{t}</text>')
    return (f'<g transform="translate({x} {y})"><rect width="78" height="112" rx="9" fill="#060c17" stroke="#fff" stroke-width="3"/>'
            + seg + text(23, 9.5, "#fff", "Året med") + text(36, 14, "#38bdf8", "Eneo") + text(54, 20, "#fff", "2026") + bars + '</g>')


def note(x, y, k, color):
    """En not som svävar i luften."""
    return (f'<g transform="translate({x} {y}) scale({k})"><path d="M6 20V3L20 0V17" fill="none" stroke="{color}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<ellipse cx="2.6" cy="20" rx="4" ry="3.2" fill="{color}"/><ellipse cx="16.6" cy="17" rx="4" ry="3.2" fill="{color}"/></g>')


def gift_scene(i, scene=None, with_sky=True):
    """En liten julscen till ett klappkort: kvällshimmel, snö, ett stort paket och en figur bredvid.
    scene="santa" ställer jultomten med ett önskebrev bredvid paketet (önskelistan)."""
    v = i % 5
    gid = f"jul-kort-glow-{i}"
    sky, sky2 = SCENE_SKIES[v]
    # mjuk vintersol, glittrande stjärnor och stora snöflingor
    decor = (f'<defs><linearGradient id="jul-kort-sky-{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky}"/>'
             f'<stop offset="1" stop-color="{sky2}"/></linearGradient></defs>'
             + (f'<rect width="320" height="180" fill="url(#jul-kort-sky-{i})"/>' if with_sky else '')
             + ('' if scene == "integration" or not with_sky else '<circle cx="270" cy="40" r="46" fill="#fff" opacity=".28"/><circle cx="270" cy="40" r="26" fill="#fffbe8" opacity=".85"/>')
             + star4(40, 36, 7, 1) + star4(196, 30, 4.5, 0.9) + star4(118, 56, 3.5, 0.8)
             + ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity="{o}"/>' for x, y, r, o in
                       [(66, 74, 3, .95), (150, 46, 2.4, .9), (232, 92, 3, .95), (304, 112, 2.4, .85), (18, 112, 2.6, .9),
                        (180, 104, 2.2, .85), (96, 30, 2.2, .9), (226, 14, 2.2, .85), (20, 58, 2, .85), (136, 86, 2, .8)]))
    # Paketets plats; i tomtescenen är paketet mindre och åt sidan, så att tomten står i fokus
    parcel_at = "translate(44 28) scale(1.38)"
    overlay = ""
    front = ""
    if scene == "integration":
        # Integrationsmönstret som julsaga: önskebrev flyger in (data in) till det stora blå paketet
        # märkt Eneo (motorn), och små klappar åker ut längs spåren till husen på kullen (data ut).
        parcel_at = "translate(112 69.6) scale(.8)"
        trail = 'fill="none" stroke="#0d64b3" stroke-opacity=".45" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="0 7"'
        prop = ('<path d="M196 180Q236 52 320 58V180Z" fill="#f4f8fc"/>'
                + f'<path d="M44 54C92 54 100 104 134 110M38 90C84 90 100 114 134 116M46 126C90 126 104 120 134 122" {trail}/>'
                + f'<path d="M186 110C218 108 222 70 252 66M186 116C222 116 232 106 262 104M186 122C216 122 226 140 252 142" {trail}/>'
                + letter(22, 47, -8) + letter(16, 83, 6) + letter(24, 119, -4)
                + house(256, 74, "#c0504d") + house(266, 112, "#0d64b3") + house(256, 150, "#2f8f72")
                + mini_parcel(212, 80, "#c0504d") + mini_parcel(222, 102, "#e9b44c", "#c0504d")
                + mini_parcel(214, 126, "#2f8f72"))
        # namnlapp på det stora paketet, ritas ovanpå paketet
        overlay = ('<g transform="translate(184 96) rotate(12)"><path d="M0 0 4-4" stroke="#8a6a45" stroke-width="1"/>'
                  '<path d="M4-10H30V2H4L0-4Z" fill="#fff" stroke="#b8c7da" stroke-width="1"/>'
                  '<text class="gift-sign-text" x="17" y="-1" text-anchor="middle" style="font-size:9px;fill:#0b4f8f">Eneo</text></g>')
    elif scene == "learn":
        # Tomten lär sig något nytt: med läsglasögonen på studerar han tavlan bredvid, som visar stegen
        # han har gjort, med den orange klickramen från de klickbara utbildningarna.
        # Klappen står framför tavlans vänstra ben; granen och snögubben i bakgrunden till höger
        parcel_at = "translate(0 122) scale(.44)"
        prop = (tree(300, 40, 0.38) + tree(254, 66, 0.22)
                + f'<g transform="translate(290 154) scale(.46) translate(0 -564)">{SNOWMAN}</g>'
                + f'<g transform="translate(14 46) scale(1.22)">{checklist_board(0, 0)}</g>'
                + f'<g class="gift-scene-santa" transform="translate(186 96) rotate(-3) scale(.98)">{santa_portrait()}</g>')
    elif scene == "aret":
        # Årets sista klapp: ett kort ur Året med Eneo står i snön bredvid tomten, och låten hörs i luften
        parcel_at = "translate(32 118) scale(.46)"
        prop = (tree(300, 40, 0.38) + tree(258, 66, 0.22)
                + f'<g transform="rotate(-5 110 100)">{story_card(68, 44)}</g>'
                + note(160, 34, 0.95, "#c0504d") + note(28, 62, 0.8, "#0d64b3") + note(50, 26, 0.65, "#2f8f72")
                + f'<g class="gift-scene-santa" transform="translate(206 100) rotate(3) scale(.98)">{santa_portrait()}</g>')
    elif scene == "santa":
        # Inzoomat på tomtens ansikte: luvan når nästan upp till kanten och rocken försvinner bakom snödrivan
        parcel_at = "translate(4 78) scale(.8)"
        prop = (tree(306, 92, 0.24)
                + f'<g class="gift-scene-santa" transform="translate(196 104) rotate(-6) scale(1.32)">{santa_portrait()}</g>'
                # en hög med klappar till vänster om tomten, runt det stora röda paketet (x 18–86, y 116–148)
                + parcel(86, 118, 30, 30, "#0d64b3")
                + parcel(28, 96, 26, 20, "#e9b44c", "#c0504d")
                + parcel(60, 100, 24, 18, "#2f8f72")
                + parcel(40, 82, 16, 14, "#a8544f", "#dbe3ee"))
    elif v == 0:
        prop = tree(244, 44, 0.42)
    elif v == 1:
        prop = f'<g transform="translate(246 84) scale(.82)">{tomte(0, 0)}</g>'
    elif v == 2:
        prop = lantern(244, 118, gid) + tree(286, 84, 0.26)
    elif v == 3:
        prop = f'<g transform="translate(246 154) scale(.56) translate(0 -564)">{SNOWMAN}</g>'
    else:
        prop = tree(232, 70, 0.32) + f'<g transform="translate(276 96) scale(.66)">{tomte(0, 0, hat="#e9b44c", coat="#4f6b62")}</g>'
    return (f'<svg class="gift-scene" viewBox="0 0 320 180" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">'
            + glow(gid) + decor
            + '<path d="M0 150Q70 122 160 140T320 128V180H0Z" fill="#eaf2fa"/>'
            + prop
            + f'<g transform="{parcel_at}"><g class="gift-parcel">{parcel_body(0 if scene == "integration" else (i * 2 + 1) % 5)}</g></g>'
            + overlay
            + '<path d="M0 162Q90 146 190 158T320 152V180H0Z" fill="#fff"/>'
            + front
            + '</svg>')


def more_art():
    """Tre små paket till rutan "Alla klappar"."""
    return ('<svg class="gift-more-art" viewBox="0 0 210 96" aria-hidden="true" focusable="false">'
            '<ellipse cx="105" cy="88" rx="100" ry="8" fill="#c9d6e6" opacity=".45"/>'
            + f'<g transform="translate(-14 14) scale(.84)">{parcel_body(1)}</g>'
            + f'<g transform="translate(50 0)">{parcel_body(0)}</g>'
            + f'<g transform="translate(124 14) scale(.84)">{parcel_body(3)}</g></svg>')


# Snödriva som ligger över kortets överkant
SNOWCAP = ('<svg class="gift-snowcap" viewBox="0 0 320 34" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
           '<path d="M2 14Q2 2 16 3H304Q318 2 318 14Q316 24 304 20Q294 32 278 21Q260 13 242 23Q224 33 204 21Q186 12 166 21Q148 31 126 21'
           'Q108 12 90 23Q70 33 52 21Q36 12 20 21Q6 28 2 14Z" fill="#f7f9fc" stroke="#cdd8e6" stroke-width="1" vector-effect="non-scaling-stroke"/></svg>')


def overview_card(i, g):
    # Kortet är en vanlig ruta med en rubrik. Länken ligger i rubriken och sträcks ut över hela
    # kortet med CSS, så att skärmläsare får ett kort länknamn och klapparna går att nå via rubriker.
    return f"""                    <li class="gift">
                        <div class="gift-link-card">
                            <span class="gift-scene-wrap" style="background:{SCENE_SKIES[i % 5][0]}">{gift_scene(i, g.get("scene"))}</span>
                            {SNOWCAP}
                            <div class="gift-text">
                                <p class="gift-latest-label">{e(g.get('latest_label', 'Senaste klappen'))}</p>
                                <p class="gift-kind">{e(g['kind'])} · {g['day']} december</p>
                                <h3 class="gift-title"><a class="gift-link" href="{ea(g['href'] if g.get('direct') else f"jul/{g['id']}.html")}">{e(g['title'])}</a></h3>
                                <p class="gift-summary">{e(g['lead'])}</p>
                                <span class="gift-cta" aria-hidden="true">Öppna klappen</span>
                            </div>
                        </div>
                    </li>"""


# Knapp som pausar snöfallet (WCAG 2.2.2). Visas av js/jul-med-eneo.js när snön faktiskt rör sig.
SNOW_TOGGLE = '<button type="button" class="jul-snow-toggle" data-snow-toggle hidden>Pausa snöfallet</button>'


def santa_html():
    """Jultomten i kälken (påskägget), delas av översikten och klappsidorna."""
    return f"""<div class="jul-santa" id="jul-santa">
                            <button type="button" class="jul-sled-btn" id="jul-sled-btn" aria-label="Hälsa på tomten">{SLED}</button>
                            {SANTA_STANDING}
                            <p class="jul-bubble" id="jul-bubble" aria-live="polite"></p>
                        </div>"""


def build_overview():
    top, bottom = shell(OVERVIEW_TITLE, OVERVIEW_DESC, "jul-med-eneo.html", f"public/images/jul/jul-med-eneo-{OG_VERSION}.png",
                        "Jul med Eneo: tidiga julklappar under december", "")
    cards = "\n".join(overview_card(i, g) for i, g in enumerate(g for g in GIFTS if not g.get("hidden")))
    teaser_scene = ('<svg class="gift-scene" viewBox="0 0 320 180" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">'
                    + glow("jul-kort-glow-t") + '<rect width="320" height="180" fill="#dbe7f3"/>'
                    + star4(40, 34, 6, 1) + star4(280, 30, 4.5, 0.9) + star4(170, 22, 3.5, 0.8)
                    + '<circle cx="70" cy="70" r="2.6" fill="#fff"/><circle cx="250" cy="80" r="2.6" fill="#fff"/><circle cx="120" cy="44" r="2.2" fill="#fff"/><circle cx="300" cy="110" r="2.2" fill="#fff"/>'
                    + '<path d="M0 150Q70 122 160 140T320 128V180H0Z" fill="#eef4fa"/>'
                    + tree(70, 60, 0.36) + lantern(128, 122, "jul-kort-glow-t")
                    + f'<g transform="translate(186 84) scale(.82)">{tomte(0, 0)}</g>'
                    # Tomtens skylt: en liten träskylt på en pinne, lite på sned
                    + '<g transform="rotate(-4 262 120)"><rect x="259.5" y="104" width="5" height="54" rx="1.5" fill="#8a6a45"/>'
                    '<rect x="218" y="70" width="88" height="40" rx="5" fill="#f3dfb8" stroke="#8a6a45" stroke-width="2.5"/>'
                    '<text class="gift-sign-text" x="262" y="87" text-anchor="middle">God jul</text>'
                    '<text class="gift-sign-text" x="262" y="102" text-anchor="middle">från oss!</text></g>'
                    + '<path d="M0 162Q90 146 190 158T320 152V180H0Z" fill="#fff"/></svg>')
    main = f"""<main id="main-content" class="jul jul-sky jul-sky-overview">
        <!-- Page Hero -->
        <section class="page-hero jul-hero">
            <!-- Skogen och snökanten i bakgrunden: samma vinterlandskap som på klappsidorna -->
            <div class="jul-hero-forest" aria-hidden="true">{forest()}{SNOW_EDGE}</div>
            <div class="container">
                <div class="jul-hero-text">
                    <span class="label">Tidiga julklappar · December {YEAR}</span>
                    <h1>Jul med <em>Eneo</em></h1>
                    <p class="hero-text">Under december har vi delat ut små klappar: guider, tips och något att le åt. Nu är den sista utdelad, och alla ligger kvar under granen. God jul!</p>
                    <div class="jul-hero-meta">
                        <p class="gifts-status" id="gifts-status" role="status"></p>
                        {SNOW_TOGGLE}
                    </div>
                </div>
                <div class="jul-hero-art" aria-hidden="true">{SCENE_LEFT}</div>
            </div>
        </section>

        <!-- Klappar -->
        <section class="gifts-section" aria-labelledby="gifts-heading">
            <div class="container">
                <h2 id="gifts-heading" class="sr-only">Klapparna</h2>
                <!--
                    Så lägger du till en klapp:
                    1. Skapa klappens egen sida i jul/ (kopiera en befintlig) och en delningsbild i public/images/jul/.
                    2. Kopiera ett <li class="gift"> här och lägg det överst i listan (före rutan "Tack för i år").
                    Klappen visas direkt. Det finns ingen datumspärr: en klapp läggs till och pushas den dag den delas ut.
                -->
                <ul class="gifts-grid" id="gifts-grid" data-year="{YEAR}">
{cards}
                    <li class="gift-teaser" id="gifts-teaser">
                        <span class="gift-scene-wrap">{teaser_scene}</span>
                        {SNOWCAP}
                        <h3 class="gift-teaser-title">Tack för i år</h3>
                        <p class="gift-teaser-text">Säcken är tom och alla klappar är utdelade. Tack för att du har tittat in. God jul och gott nytt år!</p>
                    </li>
                </ul>
            </div>
        </section>
    </main>"""
    (repo / "jul-med-eneo.html").write_text(top + main + bottom, encoding="utf-8")


# ── En sida per klapp ──
def body_html(g, prefix):
    parts = []
    if "video" in g:
        vid, vtitle = g["video"]
        parts.append(f"""                        <div class="gift-video">
                            <iframe src="https://www.youtube.com/embed/{vid}" title="{ea(vtitle)}" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
                        </div>""")
    if "stickers" in g:
        items = "\n".join(f'''                            <li>
                                <a class="gift-sticker-zoom" href="{prefix}public/images/klistermarken/{f}.png" data-title="{ea(name)}" data-alt="{ea(alt)}" data-size="{ea(size)}"><span class="sr-only">Visa större: </span><img src="{prefix}public/images/klistermarken/{f}-liten.png" alt="{ea(alt)}" width="720" height="{STICKER_H[f]}" loading="lazy"></a>
                                <a class="gift-sticker-dl" href="{prefix}public/images/klistermarken/{f}.png" download><span>Ladda ned<span class="sr-only"> {e(name)},</span> PNG, {size}</span></a>
                            </li>''' for f, name, alt, size in g["stickers"])
        parts.append(f'                        <h2 class="gift-section-title">{e(g["stickers_heading"])}</h2>\n'
                     f'                        <ul class="gift-stickers">\n{items}\n                        </ul>')
    if "points_heading" in g:
        parts.append(f'                        <h2 class="gift-section-title">{e(g["points_heading"])}</h2>')
    if "terms" in g:
        rows = "\n".join(f"                            <div><dt>{e(t)}</dt><dd>{e(d)}</dd></div>" for t, d in g["terms"])
        parts.append(f'                        <dl class="gift-points">\n{rows}\n                        </dl>')
    else:
        def point(p):
            title = e(p[0]) if len(p) < 3 else f'<a class="gift-point-link" href="{ea(local(p[2], prefix))}">{e(p[0])}</a>'
            return f"                            <li><strong>{title}</strong><span>{e(p[1])}</span></li>"
        rows = "\n".join(point(p) for p in g["points"])
        parts.append(f'                        <ul class="gift-points">\n{rows}\n                        </ul>')
    return "\n".join(parts)


def build_gift(i, g):
    url = f"jul/{g['id']}.html"
    title = f"{g['title']} - Jul med Eneo - Eneo.ai"
    # En klapp kan ha en egen delningsbild (og_image, og_alt); annars byggs en i julens stil
    image, image_alt = g.get("og_image", (f"public/images/jul/{g['id']}-{OG_VERSION}.png",
                                          f"Tidig julklapp från Eneo: {g['title']}"))
    assert (repo / image).is_file() or "og_image" not in g, f"delningsbilden saknas: {image}"
    top, bottom = shell(title, g["lead"], url, image, image_alt, "../")
    if g.get("hidden"):
        # Dold klapp: går att nå med direktlänk men indexeras inte
        top = top.replace('    <meta name="viewport"', '    <meta name="robots" content="noindex, nofollow">\n    <meta name="viewport"', 1)
        assert 'name="robots"' in top
    if g.get("wishform"):
        # Önskelistan: eget innehåll, en CSP som bara släpper fram formulärtjänsten och ett eget skript
        content = wish_html()
        top = top.replace('    <meta charset="UTF-8">\n',
                          f'    <meta charset="UTF-8">\n    <meta http-equiv="Content-Security-Policy" content="{WISH_CSP}">\n', 1)
        bottom = bottom.replace('<script src="../js/jul-med-eneo.js?v=5"></script>',
                                '<script src="../js/jul-med-eneo.js?v=5"></script>\n    <script src="../js/jul-onskelista.js?v=2"></script>')
        # CSP:n tillåter inga inline-händelsehanterare: temaknappen och mobilmenyn kopplas i stället
        # in från js/jul-onskelista.js
        for handler in (' onclick="Eneo.toggleTheme()"', ' onclick="Eneo.toggleMobileMenu()"'):
            assert top.count(handler) == 1
            top = top.replace(handler, "")
        assert "Content-Security-Policy" in top and "jul-onskelista.js" in bottom and " onclick=" not in top + bottom
    else:
        content = (body_html(g, "../") + '\n                        <div class="gift-actions">\n'
                   f'                            {link_html("gift-btn", g['href'], g['link'], g['ext'], "../", g.get('download', False))}\n'
                   f'{secondary_html(g)}                        </div>')
    share = "https://www.linkedin.com/sharing/share-offsite/?url=" + quote(SITE + url, safe="")
    main = f"""<main id="main-content" class="jul jul-sky">
        <section class="gift-page">
            <div class="gift-layout">

                <div class="gift-main">
                <div class="gift-topbar">
                    <a class="gift-back" href="../jul-med-eneo.html">Alla klappar</a>
                    {SNOW_TOGGLE}
                </div>

                <!-- Klappen -->
                <article class="gift-card" id="gift-card">
                    {SNOWCAP}
                    <div class="gift-body">
                        <p class="gift-kicker">Tidig julklapp · {g['day']} december</p>
                        <p class="gift-kind">{e(g['kind'])}</p>
                        <h1>{e(g['title'])}</h1>
                        <p class="gift-lead">{e(g['lead'])}</p>
{content}
                        <div class="gift-share">
                            <span class="gift-share-label">Dela klappen</span>
                            <a class="gift-share-link" href="{ea(share)}" target="_blank" rel="noopener">LinkedIn<span class="sr-only"> (öppnas i ny flik)</span></a>
                            <button type="button" class="gift-share-link" id="gift-copy" data-url="{SITE}{url}" hidden>Kopiera länk</button>
                            <span class="sr-only" id="gift-copy-live" aria-live="polite"></span>
                        </div>
                    </div>
                </article>

{lightbox_html(g)}

                <a class="gift-more-card" href="../jul-med-eneo.html">
                    {more_art()}
                    <span class="gift-more-text">
                        <span class="gift-more-title">Alla klappar ligger under granen</span>
                        <span class="gift-more-cta">Se alla klappar i Jul med Eneo</span>
                    </span>
                </a>
                </div>

                <!-- Julscen: illustrationerna är ren dekoration. Nedanför dem slingrar sig kälkens spår över
                     hela sidan, och tomten skymtar på väg ut vid högerkanten. Klickar man på honom vänder
                     han kälken, kliver ur och önskar god jul (se js/jul-med-eneo.js). -->
                <div class="jul-stage">
                    <!-- Skogen och snön i bakgrunden: illustrationerna står som en del av skogen -->
                    <div class="jul-forest" aria-hidden="true"><div class="jul-forest-inner">{forest()}<div class="jul-snow">{SNOW_EDGE}</div></div></div>
                    <div class="jul-scene jul-scene-left" aria-hidden="true">{SCENE_LEFT}</div>
                    <div class="jul-scene jul-scene-right" aria-hidden="true">{SCENE_RIGHT}</div>
                    <div class="jul-tracks"><div class="jul-tracks-inner">{TRACKS}
                        {santa_html()}
                    </div></div>
                </div>
            </div>
        </section>
    </main>"""
    out = repo / url
    out.parent.mkdir(exist_ok=True)
    out.write_text(top + main + bottom, encoding="utf-8")


# ── Delningsbilder 1200×630 (PNG, renderade med headless Chromium) ──
LOGO = re.search(r'<svg aria-hidden="true" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 650 172".*?</svg>', TOP, re.S).group(0)
# Delningsbilden är ett ljust dagslandskap, så logotypens text är mörk
LOGO = re.sub(r'style="[^"]*"', 'style="height:46px;width:auto;fill-rule:evenodd;clip-rule:evenodd"', LOGO, count=1).replace('class="logo-text"', 'fill="#13233d"')

# Dagsfärgerna från jul-med-eneo.css (ljust tema), så att skogen ser ut som på sidan
OG_COLORS = ("--jul-far-1:#9fcdbd;--jul-far-2:#aed7c8;--jul-far-3:#bce0d2;--jul-trunk-far:#b7a48f;"
             "--jul-mid-1:#5fa68f;--jul-mid-2:#6db39b;--jul-mid-3:#7cc0a8;--jul-trunk-mid:#8f7a66;"
             "--jul-tree-snow:#f4f8fc;--jul-snow:#f6fafd;--jul-snow-back:#e6f1fa")


def og_html(label, title, scene=None):
    """Delningsbild 1200×630: vinterlandskap med skogen och julgranen, texten till vänster mot ren himmel."""
    size = 78 if len(title) <= 22 else 66 if len(title) <= 30 else 56
    fonts = (repo / "public/fonts").as_uri()
    return f"""<!DOCTYPE html><html lang="sv"><head><meta charset="UTF-8"><style>
@font-face {{ font-family: 'Newsreader'; src: url('{fonts}/newsreader-latin.woff2') format('woff2'); font-weight: 200 800; }}
@font-face {{ font-family: 'Plus Jakarta Sans'; src: url('{fonts}/plus-jakarta-sans-latin.woff2') format('woff2'); font-weight: 200 800; }}
:root {{ {OG_COLORS} }}
* {{ margin: 0; box-sizing: border-box; }}
body {{ width: 1200px; height: 630px; overflow: hidden; position: relative; font-family: 'Plus Jakarta Sans', sans-serif; color: #13233d;
  background: linear-gradient(#a9d8f5 0, #c8e6f9 380px, #dbeffc 100%); }}
/* Snöfall, glesare bakom texten */
.flakes {{ position: absolute; inset: 0; background: radial-gradient(#fff 2.4px, transparent 3px) 20px 30px / 90px 110px, radial-gradient(#fff 3.4px, transparent 4px) 70px 90px / 150px 170px;
  -webkit-mask-image: linear-gradient(90deg, rgba(0,0,0,.35) 0, rgba(0,0,0,.35) 560px, #000 760px); }}
.sun {{ position: absolute; left: 1010px; top: 24px; width: 180px; height: 180px; border-radius: 50%;
  background: radial-gradient(circle, #fdf8e4 0 34%, rgba(255,255,255,.55) 35% 52%, rgba(255,255,255,.28) 53% 70%, transparent 71%); }}
/* Skogen tonar ut åt vänster så att texten står mot ren himmel */
.forest {{ position: absolute; left: 0; bottom: 118px; width: 1200px; height: 330px;
  -webkit-mask-image: linear-gradient(90deg, transparent 0, transparent 500px, rgba(0,0,0,.45) 640px, #000 800px); }}
.forest svg {{ width: 100%; height: 100%; }}
.edge {{ position: absolute; left: 0; bottom: 90px; width: 1200px; height: 60px; }}
.edge svg {{ width: 100%; height: 100%; }}
.ground {{ position: absolute; left: 0; right: 0; bottom: 0; height: 92px; background: var(--jul-snow); }}
.scene {{ position: absolute; left: 790px; bottom: 34px; width: 330px; height: 510px; }}
.scene svg {{ width: 100%; height: 100%; }}
/* Klappens egen scen (gift_scene utan himmel) till höger, i stället för granen med tomten */
.gift-og-scene {{ position: absolute; right: -20px; bottom: 0; width: 720px; height: 405px;
  -webkit-mask-image: linear-gradient(90deg, transparent 0, #000 70px); }}
.gift-og-scene svg {{ width: 100%; height: 100%; }}
/* Tomtens miner styrs annars av jul-med-eneo.css: visa bara den nyfikna */
.gift-scene-santa [class*="wish-mood-"] {{ display: none; }}
.gift-scene-santa .wish-mood-curious {{ display: inline; }}
.gift-sign-text {{ font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800; }}
.text {{ position: absolute; left: 80px; width: 620px; top: 150px; }}
.label {{ font-size: 23px; font-weight: 700; letter-spacing: 0.14em; text-transform: uppercase; color: #a3262d; margin-bottom: 20px; }}
h1 {{ font-family: 'Newsreader', serif; font-size: {size}px; font-weight: 700; line-height: 1.08; letter-spacing: -0.03em; color: #0b1f3a; text-wrap: balance; }}
.logo {{ position: absolute; left: 80px; bottom: 40px; }}
.site {{ position: absolute; left: 80px; top: 92px; font-size: 22px; font-weight: 600; color: #2c4a6e; }}
</style></head><body>
<div class="sun"></div><div class="flakes"></div>
{'' if scene else f'<div class="forest">{forest()}</div>'}
<div class="edge">{SNOW_EDGE}</div><div class="ground"></div>
{f'<div class="gift-og-scene">{scene}</div>' if scene else f'<div class="scene">{SCENE_LEFT}</div>'}
<p class="site">Jul med Eneo</p>
<div class="text"><p class="label">{e(label)}</p><h1>{e(title)}</h1></div>
<div class="logo">{LOGO}</div>
</body></html>"""


async def build_images():
    from playwright.async_api import async_playwright
    out = repo / "public/images/jul"
    out.mkdir(parents=True, exist_ok=True)
    tmp = Path(__file__).with_name("og-tmp.html")
    jobs = [("jul-med-eneo", "December 2026", "Tidiga julklappar från Eneo", None)]
    # En klapp med egen scen (integration eller learn) får scenen i delningsbilden; övriga får granen med tomten
    jobs += [(g["id"], f"Tidig julklapp · {g['kind']}", g["title"],
              gift_scene(i, g["scene"], with_sky=False) if g.get("scene") in ("integration", "learn") else None)
             for i, g in enumerate(GIFTS) if "og_image" not in g and not g.get("direct")]
    only = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--image=")]
    if only:
        jobs = [j for j in jobs if j[0] in only]
        assert jobs, "okänt id i --image"
    async with async_playwright() as p:
        # Sätt CHROME_PATH för att använda en installerad Chrome; annars används Playwrights egen Chromium
        import os
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None, args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        for name, label, title, scene in jobs:
            tmp.write_text(og_html(label, title, scene), encoding="utf-8")
            await pg.goto(tmp.as_uri())
            await pg.evaluate("document.fonts.ready")
            await pg.screenshot(path=str(out / f"{name}-{OG_VERSION}.png"))
            # FASTOCTREE behåller små färgytor (gröna bockar, guldstjärnor) som MEDIANCUT slår ihop med större ytor
            # Minska filstorleken (ca 650 kB -> ca 100 kB) utan synlig skillnad
            from PIL import Image
            Image.open(out / f"{name}-{OG_VERSION}.png").convert("RGB").quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(out / f"{name}-{OG_VERSION}.png", optimize=True)
        await b.close()
    tmp.unlink()


build_overview()
for i, g in enumerate(GIFTS):
    if not g.get("direct"):
        build_gift(i, g)
if "--no-images" not in sys.argv:
    asyncio.run(build_images())
print("skrev översikt och", sum(not g.get("direct") for g in GIFTS), "klappsidor")
