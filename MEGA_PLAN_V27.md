# BOB · ECHO-7 — MEGA PLAN V2.7 «Nordiska Ögat»

**Datum:** 2026-11-24  
**Mål:** laga kartan, laga alla knappar, implementera Sveriges gratiskameror, fortsätta med förbättringar och nya funktioner — utan frågor, proffsigt, verifierat.

---

## 0. Autonomt målval (varför Bob och inte Ashen)

Uppdraget nämner «karta», «knappar» och «Sveriges gratis kameror». Analyseunderlaget är entydigt:

- `C:\Users\Genc\Desktop\Bob_project_upload.zip` innehåller `actions/camera_map_controller.py`, `actions/map_controller.py`, `core/map_html_generator.py`, `dashboard/static/world_map.html`, `sweden_cameras.json`, `ui.py`, `requirements.txt` och `readme.md` — allt som efterfrågas finns i Bob.
- `sweden_cameras.json` finns **endast** i Bob-projektet; Ashen har ingen karta och inga kameror förutom `V`-toggeln (first/third person).
- Skrivbordszipen är den leveranspunkt användaren tidigare bad uppdatera.

**Beslut:** all kod i denna iteration sker i `C:\Users\Genc\Desktop\Bob`. Ashen v2.6 är levererat och rörs inte.

---

## 1. Självanalys — vad som faktiskt är trasigt (med bevis)

| ID | Bevis | Effekt | Åtgärd |
|---|---|---|---|
| M1 | `core/map_html_generator.py:10` bygger en f-string med `{camera_cards}`, `{available_count}`, `{total_cameras}` **innan** de definieras (`:119-146`); `json` aldrig importerat (`:146`); funktionen har `self` men är ett fristående module| NameError vid anrop — generatorn är död kod | Skriv om till rena, testbara funktioner med `html.escape`, korrekt ordning och import |
| M2 | `dashboard/static/world_map.html:114` + `:991-995`: `panelToggle` sätter `body.hidden`, men `.body { display: grid }` (`:35`) slår UA-regeln `[hidden]{display:none}` | «Dölj»-knappen döljer ingenting | Styr `style.display` explicit |
| M3 | `sweden_cameras.json` refereras aldrig från kartan (endast `core/map_html_generator.py:7`, som aldrig anropas) | «Sveriges gratiskameror» finns inte i gränssnittet | Generera `sweden_cameras.js`, ladda som layer/filter/källa, inkludera i sök, zoom, export och räknare |
| M4 | `actions/map_controller.py:20-82` kan bara `open/close/toggle/reload/status/all` | Röststyrning saknar `sweden`, `search`, `region`, `export` | Utöka action + TOOL-schema |
| M5 | `actions/camera_map_controller.py:39-67` öppnar alltid `self.camera_index` (0) för varje backend och lägger till dubbletter | «Alla kameror» hittar bara kamera 0, fyra gånger | Sök index 0..N, deduplicera, returnera backendnamn |
| M6 | `actions/camera_map_controller.py:148` `while self._running` men `_running=False` sätts aldrig till `True` | `start_stream` returnerar direkt med 0 frames | Sätt flaggan i `start_stream`, lägg till `stop_stream` |
| M7 | `ui.py:5166,5194` använder `cv2` utan moduloimport (enda importen är lokal i `_cam_loop:5236`) | `NameError` i `_on_cam_mode_change` och `set_camera_filter` | Säker lazy import + `getattr`-fallback |
| M8 | `ui.py:5161` `self._cam_stop.value()` — `threading.Event` har `is_set()`, inte `value()` | Alla lägesändringar loggar fel | Byt till `is_set()` |
| M9 | `ui.py:5227-5230` threadens target är en **tuple**, inte ett anrop | `start_camera_by_index` startar aldrig någon stream | Använd lambda som anropar `_cam_loop(c, f, m)` |
| M10 | `ui.py:5190-5204` sparar `_cam_filter` men `_cam_loop:5257` tillämpar den aldrig | Filterknappar/filterkommandon gör inget | Applicera filter i frame-loopen |
| M11 | `ui.py:5175` använder `self._cam_status_lbl` som aldrig skapas | Ytterligare `AttributeError` i lägesändring | Använd befintlig thread-safe logg + signal |
| M12 | `gpu_optimization.py:14` `settings = """` med `\U...` → `SyntaxError`; `bob/memory/status_tracker.py` är en **textfil** med `.py`-ändelse (data, inte kod) | Compile-gate röd | Gör strängen raw; låt datafilen vara och exkludera den explicit i gate |
| B1 | Ast-granskning: 41 Qt-knappar i `ui.py`, 0 inline, 0 utan `connect`; 12 HTML-knappar, 12 med click-listener | Knapparna är *kopplade*, men flera beter sig fel (M2, M7-M11) → laga funktion, inte bara wiring | Funktionella tester per knapp/handler |

**Slutsats:** kartan har en död generator, en icke-fungerande «Dölj»-knapp och ingen svensk katalog; kameran har fem separata buggar som gör indexval, lägen och filter verkningslösa. Alla knappar är signalbundna men flera slotar kraschar. Detta är en funktionsreparation, inte en omskrivning av hela appen.

---

## 2. Scope och gränser

**Gör:**
- Gör `sweden_cameras.json` till en riktig, offline-fungerande datakälla i kartan.
- Laga alla ovanstående defekter.
- Lägg till: `SVERIGES KAMEROR`-knapp, svensk källfiltrering, sök/zoom/export av katalogen, rikare `map_controller`, kameradetektering som action, fungerande bildfilter, QA-hook `window.bobMapStats()`.
- Uppdatera `readme.md`, `requirements.txt`, `plugins/bob_map_status.py`, `plugins/bob_camera_commands.py`.
- Paketera om `Bob_project_upload.zip` på skrivbordet **efter** gröna tester.

**Gör inte:**
- Inga påhittade direkt-URL:er till kameror. Katalogposter utan verifierad offentlig bildadress visas som **plats + länk till offentlig källa**, aldrig som påstådd live-feed.
- Ingen åtkomst till privata/ lösenordsskyddade kameror, inga kringgåenden av autentisering, ingen inventering av privata hemkameror. Endast öppet publicerade trafik-, webb- och platskameror.
- Inga nya externa konstnärliga/audio-assets, inga pop-up-fönster under QA, inga frågor till användaren.

---

## 3. Arbetsströmmar

### W1 — Kartgenerator och svensk katalog
- [KLAR] Skriv om `core/map_html_generator.py` till rena funktioner: `load_sweden_cameras`, `normalise_camera_entries`, `generate_sweden_camera_script`, `write_sweden_camera_script`, `generate_sweden_camera_html`, `refresh_map_data`.
- [KLAR] Komplettera `sweden_cameras.json` med `catalog_version`, `country`, `source_url` där källan är öppet dokumenterad; behåll alla befintliga poster (Oslo märks `NO` och räknas inte som svensk).
- [KLAR] Generera `dashboard/static/sweden_cameras.js` från JSON (script-tag → fungerar även vid `file://`-fallback).

### W2 — Kartan i browser/webengine
- [KLAR] Ladda `sweden_cameras.js`, bygg `sweden`-lager + filterkryssruta + källalternativ.
- [KLAR] Inkludera svenska poster i `updateCameraTypeOptions`, `matchesCameraFilters`, `applyCameraFilters`, `fitCameraMatches`, `exportCameras`, `cameraCount`, `cameraLoadSummary`.
- [KLAR] Lägg till `SVERIGES KAMEROR`-knapp och länk till offentlig källa i detaljpanelen.
- [KLAR] Laga `panelToggle` (`style.display`), lägg till `window.bobMapStats()` för QA.

### W3 — Knappar och kontroller
- [KLAR] Verifiera med AST att alla Qt-knappar fortfarande har slot och att alla HTML-knappar har listener.
- [KLAR] Laga `_on_cam_mode_change`, `set_camera_filter`, `_cam_loop`, `start_camera_stream`, `start_camera_by_index`, `stop_camera_stream` i `ui.py` (thread-safe signal för lägesbyte).
- [KLAR] Laga `actions/camera_map_controller.py`: detektering, flaggor, filter, `stop_stream`, TOOL/action.

### W4 — Röststyrning och pluginstatus
- [KLAR] `actions/map_controller.py`: `sweden`, `search`, `region`, `export`, rikare `status`, uppdaterat TOOL-schema.
- [KLAR] `plugins/bob_map_status.py` och `plugins/bob_camera_commands.py`: rapportera katalog, lager, nya kommandon.

### W5 — Nya funktioner / förbättringar
- [KLAR] Kamerafilter (grayscale / high contrast / sepia / edge / none) fungerar i UI och action.
- [KLAR] Kameradetektering returnerar en lista med index, backend, upplösning och fps.
- [KLAR] `gpu_optimization.py` kompilerar igen (raw-string) — ren förbättring utan beteendeförändring.

### W6 — Dokumentation, QA och leverans
- [KLAR] `readme.md` + `requirements.txt` uppdaterade (ny källa, kommandon, filter, QA).
- [KLAR] Alla QA-gates gröna; `Bob_project_upload.zip` ompaketerad från den verifierade katalogen.

---

## 4. QA-gates (inga fönster, inga frågor)

| Gate | Kommando / kontroll | Krav |
|---|---|---|
| G1 | `py -3 -m py_compile` på alla ändrade `.py` | 0 fel |
| G2 | AST-granskning: knappar ↔ slots, HTML-knappar ↔ listeners | 0 oanslutna |
| G3 | `node --check` på kartans inline-JS och `sweden_cameras.js` | 0 fel |
| G4 | Data: JSON läsbart, alla poster har lat/lng, `NO` exkluderas, källor har attribution | 0 fel |
| G5 | Headless funktionsprov: generator, action-handlers, filterlogik, pluginstatus — **ingen GUI startas** | 0 fel |
| G6 | Dokument: readme/requirements nämner nya funktioner, versionsspår V2.7 | 0 fel |
| G7 | Zip: scrutinerad med `System.IO.Compression.ZipFile`, jämför changed files mot källan | 0 fel |

Vid fel: maximalt tre försök per defekt, med ny diagnos mellan försöken.

---

## 5. Leveranser

1. `MEGA_PLAN_V27.md` — denna plan, med `[KLAR]`-checklista när allt är verifierat.
2. Reparerad karta med Sveriges gratiskameror som förstaklasslager.
3. Alla knappar funktionella (bevisade via G2 + G5).
4. Nya funktioner: svensk källfiltrering, `SVERIGES KAMEROR`, kameradetektering, bildfilter, `bobMapStats`.
5. Uppdaterade `readme.md`, `requirements.txt`, pluginstatus.
6. Uppdaterad `C:\Users\Genc\Desktop\Bob_project_upload.zip`.

---

## 6. Verifiering — utförd, inte påstådd

| Gate | Resultat | Bevis |
|---|---|---|
| G1 — Python-syntax | **PASS** | 250 `.py`-filer kompilerade, 0 fel (`bob/memory/status_tracker.py` är en datafil med `.py`-ändelse och exkluderas medvetet) |
| G2 — Knappar | **PASS** | `ui.py`: 68 knappanrop, 42 tilldelade, 0 inline, 0 oanslutna. `world_map.html`: 13/13 knappar med click-listener. Inga `DANGLING_SLOT` efter Qt-arv-whitelist (`QWidget.hide` m.m.). |
| G3 — JavaScript | **PASS** | `node --check` på `sweden_cameras.js` och kartans inline-JS (49 685 tecken): 0 fel |
| G4 — Data | **PASS** | JSON läsbart, 10 poster / 9 `SE` / 1 `NO` (Oslo exkluderad från svenska summan), alla lat/lng inom giltigt intervall, attribution närvarande, HTML escape-testat |
| G5 — Headless funktion | **PASS** | `bob_qa_v27.py`: **48/48** — generator, 12 `map_controller`-actions, 6 `camera_map_controller`-actions, UI-brygga, pluginstatus, filter, export, QA-hook. Ingen GUI startades; inga nya `pythonw`-processer. |
| G6 — Dokumentation | **PASS** | `readme.md` innehåller V2.7-avsnitt, källtabell, röstkommandon och regressionsfixar; `requirements.txt` dokumenterar genereringen av `sweden_cameras.js` |
| G7 — Zip | **PASS** | 402 entries; SHA256-jämförelse av alla 14 ändrade/nya filer mot `Bob_project_upload.zip`: **0 avvikelser** |

**Ytterligare förbättringar som upptäcktes och åtgärdades under QA:**
- Worker-trådar har ingen Qt-eventloop — `QTimer.singleShot` från en action skulle aldrig ha kört. En generisk `_ui_callback_sig`-brygga lades till i `MainWindow` och exponeras som `JarvisUI.run_on_ui_thread()`; `map_controller` använder den nu.
- Katalogposter utan verifierad bildadress får nu ett tydligt meddelande i detaljpanelen i stället för ett tomt kort.
- `allCameras` laddar nu om katalogen explicit, så knappen fungerar även om listan rensats.

**Slutomdöme:** `VERIFICATION: PASS · 48/48 QA · 0 syntaxfel · 0 oanslutna knappar · 0 zip-avvikelser · 0 pop-up-fönster`.

*Status: **KLAR** — levererad 2026-11-24.*
