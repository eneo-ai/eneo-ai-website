# Guide: klickbara utbildningar med video och speakerröst

Så här bygger vi utbildningar som
[Personlig assistent i Eneo](https://eneo.ai/utbildning/personlig-assistent.html):
en skärminspelning blir en klickbar utbildning i steg, plus samma flöde som
video med uppläst speakerröst och textning.

Den som använder Claude Code i det här repot kan låta skillen `ny-utbildning`
göra hela arbetet. Den frågar bara var videofilen ligger. Guiden beskriver
samma arbetsgång, så att den går att följa för hand, granska och förbättra.

## Innehåll

1. [Konceptet](#1-konceptet)
2. [Spela in videon](#2-spela-in-videon)
3. [Översikt över arbetsgången](#3-översikt-över-arbetsgången)
4. [Steg för steg](#4-steg-för-steg)
5. [Skriva stegen](#5-skriva-stegen)
6. [Skriva speakermanuset](#6-skriva-speakermanuset)
7. [Speakerröst med ElevenLabs](#7-speakerröst-med-elevenlabs)
8. [Kontroller innan publicering](#8-kontroller-innan-publicering)
9. [Vanliga fel](#9-vanliga-fel)
10. [Filer och verktyg](#10-filer-och-verktyg)

## 1. Konceptet

En utbildning är en egen sida, `utbildning/<slug>.html`, i ett eget
utbildningsläge: en smal banner i stället för sajtens meny. Sidan har tre delar.

- **Startsidan** förklarar hur utbildningen fungerar och erbjuder videon som
  alternativ, i en mörkblå ruta.
- **Stegen**: en skärmbild ur videon per steg och en pratbubbla med
  instruktionen. Ett steg är något av två slag:
  - **Mål** (`target`): användaren ska klicka på en yta (en knapp, ett fält) för
    att gå vidare. En orange ram visar var.
  - **Ytor** (`spots`): numrerade ytor som användaren klickar på för att läsa
    vad som syns, till exempel en tabell eller ett svar. Sedan går hen vidare
    med Nästa.
- **Slutsidan** sammanfattar vad användaren har lärt sig och erbjuder videon.

Varje steg har en delbar länk (`#steg-6`, `#steg-6-yta-2`) och en knapp
"Se det här i videon", som spelar videon från stegets tidpunkt på samma yta
som skärmbilden.

Videon har en uppläst speakerröst och svensk textning. Allt ligger på vår
egen server: videon, bilderna och textningen. Ingen YouTube och inga andra
tredjeparter.

Spelaren (`js/utbildning.js`) och stilarna (`css/utbildning.css`) är
gemensamma för alla utbildningar. En ny utbildning består bara av en sida, en
video, skärmbilder och en textningsfil. Allt innehåll i stegen ligger som
JSON i sidan, i `<script type="application/json" id="ut-data">`.

## 2. Spela in videon

Inspelningen avgör hur bra utbildningen blir. Tänk på detta:

- **Ett sammanhängande, riktigt arbetsflöde** på 2–4 minuter. Det ger 15–20
  steg i 4–6 kapitel.
- **Påhittade uppgifter.** Använd testdata, som Smultronhamns kommun, och ett
  demokonto. Inga riktiga personer, ärenden eller personuppgifter. Profilbilder
  och andra fönster går att sudda i efterhand, men det är bättre att undvika
  dem.
- **Lugnt tempo.** Låt muspekaren stanna en stund på det som klickas. Vänta
  tills svar och dokument är klara innan nästa moment.
- **Fast fönsterstorlek** under hela inspelningen. Bildens storlek blir
  skärmbildernas storlek, och klickytorna anges i den bildens pixlar.
- **Kontrollera och justera först.** Titta igenom inspelningen. Mindre
  justeringar, som att korta början och slutet, ta bort en lång väntan eller
  sudda något, kan Claude göra med ffmpeg i Claude Code (skillen föreslår dem
  själv). Gör dem innan arbetet börjar: alla tider i utbildningen utgår från
  videon, så den ska inte ändras efteråt.
- Ljud behövs inte. Har videon redan ett berättarspår kan det transkriberas
  och bli underlag för manuset.

## 3. Översikt över arbetsgången

```
färdig video
  │ 1. förbered: bildrutor, kontaktark, scenbyten          forbered_video.py
  │ 2. händelselogg: vad händer, sekund för sekund          (läs kontaktarken)
  │ 3. koda webbvideon (utan ljud)                          koda_webbvideo.py
  │ 4. steglista: kapitel, steg, texter, klickytor          steg.json + rutnat.py
  │ 5. bygg skärmbilder och steg-data, granska ytorna       bygg_utbildning.py
  │ 6. skapa sidan ur mallen                                utbildning/personlig-assistent.html
  │ 7. speakermanus, kontrollera längden                    manus.vtt + manus.py
  │ 8. speakerröst, ett klipp per segment                   ElevenLabs
  │ 9. hämta klippen och mixa dem på videon                 ladda_ned_klipp.py, mixa_speaker.py
  │10. textning, testa lokalt, granska                      manus.py textning, kontrollera_sidan.py
  ▼11. commit och push till main, efter godkännande
```

Skripten ligger i `.claude/skills/ny-utbildning/scripts/`. De kräver bara
[uv](https://docs.astral.sh/uv/). ffmpeg och Pillow hämtas av `uv run --with …`,
så inget behöver installeras i systemet. Sidkontrollen använder den
Playwright som redan finns på maskinen.

## 4. Steg för steg

Exemplen nedan använder `SK=.claude/skills/ny-utbildning/scripts` och kör
från repots rot. `ARB` är en arbetsmapp utanför repot, till exempel bredvid
videon (`D:\eneo-website\utbildning-<slug>\`). Där sparas allt som inte ska
publiceras: bildrutor, manus, klipp och steglistan.

### 4.1 Förbered videon

```bash
uv run --with imageio-ffmpeg --with pillow python $SK/forbered_video.py VIDEO.mp4 $ARB
```

Skriptet skapar:
- `info.json` med längd, storlek och om videon har ljud
- `bildrutor/`: en bild var 0,5 s, där `0001.png` är 0,0 s och `0003.png` är 1,0 s
- `ark/ark-NN.png`: kontaktark med 20 bilder per ark, en per sekund, med tidsstämpel
- `scener.txt`: tidpunkter där bilden ändras tydligt, bra kandidater till steg

### 4.2 Gör en händelselogg

Gå igenom kontaktarken i ordning och skriv ned vad som händer och när, i
`$ARB/handelser.md`:

```
0,0  Startsidan för Personlig assistent. Muspekaren mot gemet.
1,5  Filfönster öppnas. Budgetfilen markeras, klick på Öppna.
5,5  Filen ligger som en bricka ovanför frågerutan. Frågan skrivs:
     "Analysera aktuell budget och identifiera …"
9,0  Skickat. Statusraden: "Läser flikar och kolumner…"
…
```

Titta på enskilda bildrutor i full storlek där något händer snabbt. Loggen är
underlaget för både stegen och manuset, så skriv exakt: knapparnas namn,
frågornas ordalydelse och siffror som syns.

Har videon ett eget berättarspår kan ljudet plockas ut med
`extrahera_ljud.py`, transkriberas med ElevenLabs (Scribe) och läggas in i
loggen.

### 4.3 Koda webbvideon

```bash
uv run --with imageio-ffmpeg python $SK/koda_webbvideo.py VIDEO.mp4 public/video/utbildning/<slug>.mp4
```

Skriptet ger en video utan ljud, 10 bilder per sekund och H.264 i samma
storlek som originalet. En video på 3 minuter blir 5–8 MB. Skärmbilderna tas
sedan ur den här filen, så tiderna stämmer med det som spelas på sidan.

### 4.4 Skriv steglistan

Skriv `$ARB/steg.json` enligt [Skriva stegen](#5-skriva-stegen). Läs av
klickytorna i pixlar med rutnätet:

```bash
uv run --with pillow python $SK/rutnat.py $ARB/bildrutor/0045.png $ARB/rutnat.png
uv run --with pillow python $SK/rutnat.py $ARB/bildrutor/0045.png $ARB/zoom.png --beskar 300,420,300,140
```

`--beskar x,y,bredd,höjd` förstorar ett utsnitt två gånger, men etiketterna
visar fortfarande koordinater i hela bilden.

### 4.5 Bygg skärmbilder och steg-data

```bash
uv run --with imageio-ffmpeg --with pillow python $SK/bygg_utbildning.py $ARB/steg.json \
  --video public/video/utbildning/<slug>.mp4 \
  --bilder public/images/utbildning/<slug> \
  --sida utbildning/<slug>.html \
  --granska $ARB/granska
```

Skriptet tar en skärmbild per steg ur webbvideon, suddar de rutor som anges i
`blur`, sparar bilderna som WebP, räknar ut utsnittet för "Zooma in" och lägger
in steg-datan i sidan. Innan sidan finns kör du utan `--sida`.

Gå igenom `granska/granska-NN.png`: de orange ramarna ska ligga exakt på det
som ska klickas eller förklaras. Skriptet avbryter och listar problemen om en
yta hamnar utanför bilden, om ett steg saknar ytor eller om ett kapitel saknar
steg.

### 4.6 Skapa sidan

Kopiera `utbildning/personlig-assistent.html` till `utbildning/<slug>.html` och
byt allt som är specifikt för utbildningen. Checklistan finns i
`.claude/skills/ny-utbildning/references/sida.md`. Kort sagt: titel,
beskrivning och delningsmetadata, bannerns etikett, bildmappen i
`data-img-base`, startsidans rubrik, ingress och omfattning, videons texter och
adresser, slutsidans sammanfattning och steg-datan. Sidan ska ha `noindex` och
får inte länkas från någon annan sida förrän den är godkänd.

### 4.7–4.9 Speakerröst

Skriv manuset enligt [Skriva speakermanuset](#6-skriva-speakermanuset), skapa
rösten enligt [Speakerröst med ElevenLabs](#7-speakerröst-med-elevenlabs) och
mixa:

```bash
python3 $SK/manus.py kontroll $ARB/speakermanus.vtt
uv run --with imageio-ffmpeg python $SK/ladda_ned_klipp.py $ARB/speakermanus.vtt $ARB/klipp KÄLLA.json …
uv run --with imageio-ffmpeg python $SK/mixa_speaker.py public/video/utbildning/<slug>.mp4 $ARB/klipp $ARB/<slug>-med-speaker.mp4
cp $ARB/<slug>-med-speaker.mp4 public/video/utbildning/<slug>.mp4
python3 $SK/manus.py textning $ARB/speakermanus.vtt public/video/utbildning/<slug>.sv.vtt
```

Mixskriptet tar bara bildspåret från videon. Det går därför bra att mixa om mot
den publicerade videon, även när den redan har ljud.

### 4.10 Testa lokalt

```bash
python3 $SK/lokal_server.py 8090            # i ett eget fönster, från repots rot
python3 $SK/kontrollera_sidan.py http://localhost:8090/utbildning/<slug>.html --steg 5
```

Vanliga `python -m http.server` klarar inte att spola i video. Därför finns en
egen server med stöd för Range-anrop. Gå sedan igenom utbildningen själv i
webbläsaren, både med mus och med tangentbord.

### 4.11 Publicera

Commit och push sker först när utbildningen är godkänd, direkt till `main`.
Sidan publiceras dold: `noindex` och ingen länk. Om och var den ska länkas, till
exempel från `utbildningar.html`, bestäms separat.

## 5. Skriva stegen

```json
{
  "chapters": ["Bifoga en fil och ställ en fråga", "Läs analysen"],
  "steps": [
    {"ch": 0, "t": 0.5, "title": "Bifoga en fil",
     "text": "Du börjar på startsidan för Personlig assistent. Klicka på gemet i frågerutan för att bifoga en fil från datorn.",
     "target": {"r": [367, 473, 34, 34], "l": "Bifoga fil"}},
    {"ch": 0, "t": 7.0, "title": "Ställ din fråga",
     "text": "Filen ligger nu som en bricka ovanför frågerutan. Skriv vad assistenten ska göra med filen. Klicka på den blå pilen för att skicka.",
     "prompt": "Analysera aktuell budget och identifiera våra största negativa avvikelser",
     "target": {"r": [961, 497, 34, 34], "l": "Skicka"}},
    {"ch": 1, "t": 22.0, "title": "Läs analysen",
     "text": "Assistenten har läst filen och svarar med en tabell och en bedömning. Klicka på ytorna.",
     "spots": [
       {"r": [378, 195, 609, 255], "l": "Tabellen", "d": "De fem nämnder som har störst negativ prognosavvikelse, rangordnade. Socialnämnden ligger först med −24 500 tkr."}
     ]}
  ]
}
```

| Fält | Betydelse |
|---|---|
| `ch` | kapitlets index (0 = första) |
| `t` | tidpunkt i webbvideon (s) där skärmbilden tas |
| `title` | kort rubrik: en handling ("Bifoga en fil") eller ett läge ("Grafen ligger i dokumentet") |
| `text` | 1–3 meningar: vad som syns, sedan vad användaren ska göra |
| `prompt` | valfritt: exakt den fråga som skrivs i videon. Den visas som "Frågan du skickar" |
| `target` | yta att klicka på: `r` = [x, y, bredd, höjd], `l` = knappens namn som det står i gränssnittet |
| `spots` | numrerade ytor: `r`, `l` (kort namn) och `d` (förklaring, 1–2 meningar) |
| `blur` | valfritt: rutor `[x0, y0, x1, y1]` som suddas, till exempel profilbilder |
| `v` | valfritt: var "Se det här i videon" börjar. Standard är `t − 1,5` |

**Riktlinjer**

- **Hellre färre steg med flera ytor** än många steg där man bara klickar
  vidare. Ett svar med tabell och bedömning blir ett steg med två ytor, inte två
  steg.
- **Ta bara med det som görs i videon.** Peka inte ut knappar och funktioner
  som inte används i flödet.
- **Välj skärmbilden när läget syns**: för ett mål strax innan klicket, för ytor
  när svaret eller dokumentet är klart.
- **Skrivna frågor** blir ett steg som visar den ifyllda frågan (`prompt`) med
  målet på skicka-knappen.
- **Texterna** skrivs i du-form, i presens och med konkreta detaljer från
  skärmen: namn, siffror, filnamn. Avsluta mål-steg med handlingen ("Klicka på
  Öppna.") och steg med ytor med "Klicka på ytorna." eller "Klicka på ytan."
- **Målytan** ska täcka hela den klickbara ytan, med några pixlar marginal.
  Små ikoner blir minst 34 × 34 px.
- **4–6 kapitel** med korta namn som beskriver vad man åstadkommer ("Lägg till
  en graf").
- Skriv på klarspråk, utan säljfraser. Utbildningen visar hur det fungerar,
  den gör ingen reklam.

## 6. Skriva speakermanuset

Manuset är en WebVTT-fil med ett block per uppläst segment. Samma fil blir
textningen på sidan.

```
WEBVTT

1
00:00:00.000 --> 00:00:06.000
I Personlig assistent bifogar vi en Excel-budget med gemet.

2
00:00:06.000 --> 00:00:12.000
Vi ber assistenten hitta budgetens största negativa avvikelser.
```

- **Tiden före pilen** är när rösten börjar. Den ligger där händelsen börjar i
  videon. **Tiden efter pilen** är när nästa segment börjar, och det sista
  segmentet slutar där videon slutar.
- **Ett segment per händelse**, 4–14 s. Rösten berättar vad som händer medan
  det händer.
- **Vi-form och presens**: "Vi markerar tabellen och citerar den."
- **Planera för 1,9 ord per sekund** med minst 0,3 s marginal. Den svenska
  rösten läser mellan 1,8 och 2,3 ord per sekund. Det första manuset räknade med
  2,2 och blev för långt i 18 av 24 segment. `manus.py kontroll` räknar ut vilka
  segment som troligen blir för långa.
- **Blir ett klipp för långt: korta texten.** Flytta inte starttiden, eftersom
  den hör ihop med bilden, och höj inte taltempot, eftersom det låter stressat.
- **Förkortningar** som "SKR:s" uttalas oftast rätt. Lyssna på dem i provet.
- **Engelska lånord** följer svenska uttalsregler. "Skillen" blev "schillen",
  eftersom sk före i uttalas som sje-ljud. Undvik bestämd form av sådana ord, eller
  använd ett namn i stället ("Klarspråk användes" i stället för "Skillen användes").
- Upprepa inte det som står i pratbubblorna ord för ord. Rösten ska berätta, och
  stegen instruerar.

## 7. Speakerröst med ElevenLabs

Vi använder ElevenLabs via deras MCP-server i Claude Code (pluginet
`elevenlabs`, inloggning med `/mcp`).

| Inställning | Värde |
|---|---|
| Röst | Elin Nilsson, Clear and Calm Swedish Narration (`4Ct5uMEndw4cJ7q0Jx0l`) |
| Modell | `eleven_v4` |
| Tagningar | 1 per segment (`generations_count: 1`) |
| Kostnad | ungefär 1 kredit per tecken, alltså cirka 1 000 krediter för en video på 3 minuter |

Arbetsgång:

1. Skapa en flow för utbildningen (`creative_create_flow`) och använd samma
   `flow_id` för alla klipp, så att de hamnar på samma ställe.
2. **Prova först två segment**: det längsta och det med svårast uttal. Jämför
   längderna med luckorna innan resten görs.
3. Skapa ett klipp per segment med texten exakt som i manuset. Skicka aldrig
   samma anrop igen för att "försöka igen": varje anrop debiteras.
4. Hämta resultatet med `creative_get_flow_run_status` när klippen är klara.
   Spara svaret som JSON. Långa svar sparas automatiskt till en fil.
5. Kör `ladda_ned_klipp.py`. Det kopplar klippen till segmenten via texten,
   mäter längden och listar klipp som är längre än sin lucka. Korta sådana
   texter och gör om bara de klippen: ta bort `segNN.mp3` och kör skriptet igen.
6. Mixa med `mixa_speaker.py`. Ljudet normaliseras till −16 LUFS och fylls ut
   med tystnad så att videon behåller sin längd.

## 8. Kontroller innan publicering

- [ ] `kontrollera_sidan.py` ger OK: sidan laddar, videon spelar med ljud,
      textningen är på och inget hämtas från andra domäner än vår egen och
      `analytics.eneo.ai`.
- [ ] Alla steg gås igenom i webbläsaren: ramarna ligger rätt och texterna
      stämmer med bilden.
- [ ] Utbildningen fungerar med tangentbordet (Tab, Enter) och har synligt
      fokus.
- [ ] Hela videon har lyssnats igenom: uttalet stämmer och inget segment klipps
      av.
- [ ] Textningsspåret finns i båda videospelarna (`<track kind="captions" … default>`).
      Det krävs för WCAG 1.2.2.
- [ ] Inga personuppgifter syns, och det som behöver suddas är suddat.
- [ ] Sidan har `noindex` och länkas inte från någon annan sida.
- [ ] Videons storlek i "Ladda ned videon (mp4, N MB)" stämmer.
- [ ] Har videon eller textningen bytts ut efter publicering: höj `?v=` i
      adresserna så att webbläsare hämtar den nya filen.

## 9. Vanliga fel

| Problem | Orsak och lösning |
|---|---|
| Den mixade videon är kortare än originalet | `-shortest` klipper vid ljudets slut. `mixa_speaker.py` fyller ut ljudet med tystnad (`apad`). |
| Det går inte att spola i videon lokalt | `python -m http.server` saknar stöd för Range. Använd `lokal_server.py`. |
| Gamla videon visas efter publicering | Webbläsarens cache. Höj `?v=` i `<source>`, `<track>` och nedladdningslänken. |
| Klickytan hamnar fel | Skärmbilden togs vid en annan tid än ytan lästes av. Läs av ytan på samma bildruta (`t × 2 + 1`) och kontrollera i `granska/`. |
| "Se det här i videon" börjar mitt i en mening | Sätt `v` på steget till början av speakersegmentet. |
| Å, ä och ö syns fel i kontaktarken | Skripten använder sajtens typsnitt i `public/fonts/`. Kör dem från repot. |
| Klippen blir för långa | Se [Skriva speakermanuset](#6-skriva-speakermanuset): korta texten. |
- **Två textningsrader samtidigt** efter "Se det här i videon": Chromium låter
  föregående rad ligga kvar om videon hoppar exakt till en radgräns. Spelaren
  (`js/utbildning.js`) landar därför 0,05 s efter stegets `v`.
- **Personuppgifter i videon**: sudda med `koda_webbvideo.py --sudda`, till
  exempel filväljarens nätverksenheter och statusraden med den interna adressen.

## 10. Filer och verktyg

**I repot**

| Fil | Innehåll |
|---|---|
| `utbildning/<slug>.html` | sidan, med steg-datan i `#ut-data` |
| `public/images/utbildning/<slug>/steg-NN.webp` | skärmbilder |
| `public/video/utbildning/<slug>.mp4` | video med speakerröst |
| `public/video/utbildning/<slug>.sv.vtt` | textning |
| `js/utbildning.js`, `css/utbildning.css` | gemensam spelare och stil. Höj `?v=` i sidorna när de ändras |
| `.claude/skills/ny-utbildning/` | skillen och skripten |

**I arbetsmappen (utanför repot)**

| Fil | Innehåll |
|---|---|
| originalvideon | färdig inspelning |
| `info.json`, `bildrutor/`, `ark/`, `scener.txt` | från `forbered_video.py` |
| `handelser.md` | händelseloggen |
| `steg.json`, `granska/` | steglistan och granskningsbilderna |
| `speakermanus.vtt` | manuset (källan till textningen) |
| `klipp/segNN.mp3`, `klipp/plan.json` | speakerklippen |

Arbetsmappen behövs om utbildningen ska ändras senare. Spara den på en plats som
säkerhetskopieras.
