---
name: ny-utbildning
description: Bygger en ny klickbar utbildning på eneo.ai från en skärminspelning. Skillen tar fram skärmbilder och steg med klickytor, en händelselogg över vad som händer i videon, ett speakermanus, en berättarröst via ElevenLabs MCP, textning och en dold utbildningssida i utbildning/. Använd den när någon vill göra en ny utbildning, utbildningsvideo, kurs, klickguide eller interaktiv genomgång av Eneo utifrån en videofil eller skärminspelning, eller vill lägga speakerröst och textning på en utbildningsvideo, även om ordet "skill" inte nämns.
---

# Ny klickbar utbildning från en video

Du bygger en utbildning som `utbildning/personlig-assistent.html`: en
skärminspelning blir en klickbar utbildning i steg, och samma flöde blir en
video med uppläst speakerröst och svensk textning. Hela arbetsgången, med
skälen bakom den, finns i `UTBILDNINGS-GUIDE.md` i repots rot. Läs
avsnitten **5. Skriva stegen** och **6. Skriva speakermanuset** innan du
skriver något av dem; de innehåller erfarenheter som är dyra att lära om.

Användaren ska bara behöva tala om var videofilen ligger. Resten gör du själv:
namn, kapitel, steg, texter, manus och röst. Användaren godkänner resultatet
i slutet. Skriv på svenska och håll användaren informerad med en kort rad
när en ny fas börjar.

## Förutsättningar

- Kör från repots rot. `SK=.claude/skills/ny-utbildning/scripts`.
- Skripten körs med `uv run --with imageio-ffmpeg --with pillow python $SK/…`
  (ffmpeg kommer från imageio-ffmpeg, inget behöver installeras).
  `manus.py` och `kontrollera_sidan.py` körs med `python3` direkt;
  den senare använder systemets Playwright.
- ElevenLabs MCP (`creative_*`-verktygen). Kontrollera tidigt med ToolSearch
  att `creative_generate_speech` finns, och anropa `creative_list_voices`
  (gratis) för att se att inloggningen fungerar. Saknas pluginet: kör
  `claude plugin marketplace add elevenlabs/plugin` och
  `claude plugin install elevenlabs@elevenlabs` (fråga först). Ett plugin
  laddas inte i en öppen session, så be användaren skriva `/reload-plugins`
  och sedan `/mcp` för att logga in på `plugin:elevenlabs:elevenlabs`.
  Fortsätt med allt som inte kräver rösten under tiden. Guiden finns även på
  https://eneo.ai/skapa-utbildningar.html#koppla-elevenlabs.

## 0. Fråga efter videon

Har användaren inte angett en sökväg: fråga var videofilen ligger, och
ingenting annat. En Windowssökväg `D:\mapp\fil.mp4` motsvarar
`/mnt/d/mapp/fil.mp4` i WSL. Läs aldrig in videons bytes i samtalet.

Alla tider i utbildningen utgår från videon, så den ska vara färdig innan
stegen skrivs. Användaren klipper oftast inte själv. Ser du under analysen långa
väntetider, misstag eller något som borde bort i början eller slutet: föreslå
justeringen med tider och gör den med ffmpeg först när användaren har sagt ja.
Spara resultatet som en ny fil i arbetsmappen (originalet lämnas orört) och kör
sedan om fas 1 på den nya filen.

Arbetsmappen (`ARB`) är en mapp bredvid videon, `utbildning-<slug>/`.
Där hamnar allt som inte ska publiceras. Innan du vet vad utbildningen handlar
om kan du använda ett preliminärt namn och döpa om mappen senare.

## 1. Förbered och förstå videon

```bash
uv run --with imageio-ffmpeg --with pillow python $SK/forbered_video.py VIDEO $ARB
```

Läs `info.json`. Gå sedan igenom **alla** kontaktark i `$ARB/ark/` i ordning,
med `scener.txt` som stöd, och titta på enskilda bildrutor i full storlek
(`$ARB/bildrutor/NNNN.png`, där bildruta n visar tiden (n−1)/2 s) där något
händer snabbt eller där text behöver läsas exakt.

Skriv händelseloggen `$ARB/handelser.md`: tid, vad som syns och vad som görs,
med exakta knappnamn, frågor ordagrant och siffror som syns. Loggen är den
"transkribering" som allt annat bygger på, så den ska vara noggrann. Notera
också personuppgifter, profilbilder och andra fönster som behöver suddas.

**Har videon ljud med tal** (`has_audio` och du hör det i transkriptet):
transkribera det med ElevenLabs och lägg in repliker med tider i loggen.
Gör så här:

1. Plocka ut ljudet:
   `uv run --with imageio-ffmpeg python $SK/extrahera_ljud.py VIDEO $ARB/ljud.mp3`
2. Skapa en flow (`creative_create_flow`) och ladda upp filen
   (`creative_create_asset_upload` med namn, `audio/mpeg` och exakt storlek i
   byte, sedan `curl -X PUT --data-binary @$ARB/ljud.mp3` till `upload_url`,
   sedan `creative_finalize_asset_upload`)
3. Kör `creative_transcribe_audio` med `connect_from` = nodens id.

Bestäm nu **slug, namn och kapitel** utifrån flödet (se
`references/sida.md` för hur en slug ser ut).

## 2. Webbvideo

```bash
uv run --with imageio-ffmpeg python $SK/koda_webbvideo.py VIDEO public/video/utbildning/<slug>.mp4
```

Från och med nu tas allt ur webbvideon, så att tiderna stämmer med det som
spelas på sidan.

**Sudda i videon** det som inte ska synas: lägg till `--sudda x0,y0,x1,y1@t0-t1`
en gång per ruta och tidsintervall. Vanliga fall är filväljare som visar
nätverksenheter och användarnamn, och webbläsarens statusrad längst ned till
vänster, som visar den interna adressen när muspekaren står på en länk. Statusraden
syns bara korta stunder; hitta dem genom att leta efter mörka pixlar i rutan
`0,818,230,836` i varje bildruta (10 per sekund). Skärmbilderna tas ur
webbvideon, så det som suddas här är suddat även i dem.

## 3. Steglista och klickytor

Skriv `$ARB/steg.json` (formatet och riktlinjerna står i guiden, avsnitt 5).
Sikta på 15–20 steg i 4–6 kapitel. Hellre färre steg med flera ytor än många
steg där man bara klickar vidare, och peka bara ut det som faktiskt görs i
videon.

Läs av varje yta i pixlar på **samma bildruta** som steget använder:

```bash
uv run --with pillow python $SK/rutnat.py $ARB/bildrutor/NNNN.png $ARB/rutnat.png
uv run --with pillow python $SK/rutnat.py $ARB/bildrutor/NNNN.png $ARB/zoom.png --beskar x,y,b,h
```

Använd utsnittet med `--beskar` för små knappar; där räcker en blick för att
få ytan rätt på någon pixel när.

## 4. Bygg och granska

```bash
uv run --with imageio-ffmpeg --with pillow python $SK/bygg_utbildning.py $ARB/steg.json \
  --video public/video/utbildning/<slug>.mp4 --bilder public/images/utbildning/<slug> \
  --granska $ARB/granska
```

Titta på **varje** `granska-NN.png`. Ramen ska ligga exakt på knappen eller
innehållet, och skärmbilden ska visa det som texten beskriver (för ett mål:
läget före klicket; för ytor: när svaret är klart). Rätta `steg.json` och kör
igen tills allt stämmer och skriptet inte listar några problem.

## 5. Sidan

Kopiera `utbildning/personlig-assistent.html` till `utbildning/<slug>.html`
och gå igenom `references/sida.md` punkt för punkt. Kör sedan
`bygg_utbildning.py` igen med `--sida utbildning/<slug>.html`, så att
steg-datan läggs in. Sidan ska ha `noindex` och får inte länkas från någon
annan sida. Om och var den ska länkas avgör användaren senare.

## 6. Speakermanus

Skriv `$ARB/speakermanus.vtt` ur händelseloggen (format och regler i guiden,
avsnitt 6): ett segment per händelse, som börjar när händelsen börjar, i
vi-form och presens. Det sista segmentet slutar vid videons slut.

```bash
python3 $SK/manus.py kontroll $ARB/speakermanus.vtt
```

Korta varje segment som markeras FÖR LÅNG innan du skapar något ljud. Flytta
inte starttider för att få plats, eftersom de hör ihop med bilden.

Sätt sedan stegens `v` i `steg.json` till starttiden för det segment där
stegets händelse börjar, så att "Se det här i videon" börjar på en hel mening.

## 7. Speakerröst (ElevenLabs MCP)

Röst: **Elin Nilsson** (`4Ct5uMEndw4cJ7q0Jx0l`), modell `eleven_v4`,
`generations_count: 1`. Hon valdes för den första utbildningen, och samma röst
ger en enhetlig serie. Byt bara röst om användaren ber om det.

1. `creative_create_flow` med namnet `Utbildning <namn> – speaker`. Använd
   dess `flow_id` i alla anrop.
2. **Prov:** skapa först det längsta segmentet och det med svårast uttal.
   Hämta status, mät längden mot luckan och kontrollera uttalet i
   ordtidsstämplarna (`words`). Blir det trångt: korta manuset innan resten görs.
3. Skapa alla segment. Texten skickas exakt som i manuset (`prompt`). Flera
   anrop kan göras parallellt. Upprepa aldrig ett anrop för att försöka igen,
   eftersom varje anrop kostar krediter. Hämta status för det som redan
   startats i stället. Avbryts ett anrop av ett nätverksfel (till exempel
   ECONNRESET): läs flowen med `creative_get_flow` och se om det finns en nod med
   segmentets text. Gör om anropet bara om noden saknas.
4. `creative_get_flow_run_status` med alla `session_ids` (högst 20 per anrop).
   Långa svar sparas automatiskt till en fil, och sökvägen syns i svaret. Är
   svaret kort: skriv en karta `{"1": "<url>", …}` till `$ARB/klipp-karta.json`.
5. ```bash
   uv run --with imageio-ffmpeg python $SK/ladda_ned_klipp.py $ARB/speakermanus.vtt $ARB/klipp SVAR1 [SVAR2 …]
   ```
   Klipp som är längre än sin lucka listas. Korta texten i manuset, ta bort
   `segNN.mp3`, gör om bara det klippet och kör skriptet igen.
6. ```bash
   uv run --with imageio-ffmpeg python $SK/mixa_speaker.py public/video/utbildning/<slug>.mp4 $ARB/klipp $ARB/<slug>-med-speaker.mp4
   cp $ARB/<slug>-med-speaker.mp4 public/video/utbildning/<slug>.mp4
   python3 $SK/manus.py textning $ARB/speakermanus.vtt public/video/utbildning/<slug>.sv.vtt
   ```
7. Skriv in videons storlek i MB i nedladdningslänkarna och kör
   `bygg_utbildning.py … --sida` igen om du ändrade `v`.

## 8. Testa

```bash
python3 $SK/lokal_server.py 8090 0.0.0.0   # i bakgrunden, från repots rot; 0.0.0.0 så att Windows-webbläsaren når den
python3 $SK/kontrollera_sidan.py http://localhost:8090/utbildning/<slug>.html --steg 5 --skarmbild $ARB/kontroll.png
```

Titta på skärmbilden. Gå också igenom några steg själv med Playwright: klicka
på målet och kontrollera att utbildningen går vidare. Sidan får bara hämta
från egen domän och `analytics.eneo.ai`. Låt servern vara igång när du lämnar över,
så att användaren kan titta själv, och stäng den (bara den du startade) när granskningen är klar.

## 9. Lämna över

Arbetsfilerna som behövs för senare ändringar ligger kvar i `$ARB`:
`steg.json`, `speakermanus.vtt`, `klipp/` och `handelser.md`.

Sammanfatta för användaren:
- adressen lokalt och var arbetsmappen ligger
- kapitel och antal steg, videons längd och storlek
- vad som suddats och om något i videon har justerats eller bör justeras
- förbrukade ElevenLabs-krediter (summan av `credit_costs`)
- vad hen bör titta och lyssna extra på

Be sedan om godkännande. **Commit och push först efter ett uttryckligt ja.**
Ta med sidan, bilderna, videon och textningen; arbetsmappen ligger utanför
repot. Hur det pushas beror på vem som kör skillen; kontrollera med
`git remote -v`:

- **`origin` är `eneo-ai/eneo-ai-website` och användaren förvaltar sajten:**
  pusha direkt till `main` (`git push origin HEAD:main`, efter rebase på
  `origin/main` om grenen ligger efter).
- **`origin` är en fork (någon annans konto):** committa på en gren
  `utbildning/<slug>`, pusha grenen till forken och öppna en pull request mot
  `eneo-ai/eneo-ai-website`, `main`, med `gh pr create`. Beskriv flödet, vilken
  Eneo-version det visar och vem utbildningen är till för. Så beskrivs det
  också för bidragsgivare på `skapa-utbildningar.html`.
