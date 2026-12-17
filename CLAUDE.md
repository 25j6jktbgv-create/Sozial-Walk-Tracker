# CLAUDE.md — Sozial Walk · Stempelkarten (Confetti Dogs)

> Projektanleitung für alle, die hieran (mit oder ohne Claude) weiterarbeiten.
> Claude Code liest diese Datei beim Öffnen des Projekts automatisch ein.
> Eine versendbare Kurz-Einführung für einen neuen Chat liegt in **`KI-BRIEFING.md`**.

Mini-Kundenverwaltung für die mobile Hundeschule **Confetti Dogs** (vormals „Hundetraining
Susi Zednik", confettidogs.de): pro Kunde eine digitale **Stempelkarte** mit 5 vergünstigten
**Sozial-Walk**-Einheiten. Single-File-**PWA** (HTML+CSS+JS in einer Datei, **kein Build,
kein Framework**), läuft offline, wird aufs iPhone als Home-Screen-App gelegt. Besitzerin ist
Programmier-Anfängerin → bewusst **einfach und minimal** halten.

---

## ⚠️ Die 6 wichtigsten Regeln (bei JEDER Änderung beachten)

1. **Version bei jedem Deploy an ZWEI Stellen synchron erhöhen** (sonst bricht das Update):
   `APP_VERSION` in `index.html` **und** `CACHE` in `sw.js` müssen denselben `vN`-String haben.
   Zusätzlich oben im `VERSIONS`-Array in `index.html` einen neuen Eintrag ergänzen.
2. **Nutzerdaten niemals löschen oder überschreiben.** Sie liegen in `localStorage`
   (Schlüssel `sozial-walk`) und sind **getrennt** vom App-Code. Ein Update tauscht nur den
   Code aus — die Daten bleiben. Schema-Änderungen nur **additiv** (siehe unten).
3. **Single-File bleibt Single-File.** Keine Frameworks, kein Build-Step, keine npm-Abhängigkeiten
   im Auslieferungsstand. Alles läuft direkt im Browser.
4. **Deploy = `git commit` + `git push` auf `main`.** GitHub Pages baut automatisch neu
   (~1–2 Min). Es gibt keinen separaten Deploy-Schritt.
5. **Icon geändert?** Den Cache-Buster `?v=N` an den Icon-URLs hochzählen (`index.html`-Links
   + `manifest.json`) und der Nutzerin sagen: App vom Home-Bildschirm entfernen und über Safari
   neu „Zum Home-Bildschirm" hinzufügen (iOS friert das Icon sonst ein).
6. **Nach Icon-/Logo-/Anleitungs-Änderung neu erzeugen:**
   `python3 make_icon.py && python3 make_anleitung.py`.

---

## Projektaufbau (Dateien)

| Datei | Zweck |
|---|---|
| `index.html` | Die komplette App: HTML + CSS + JS inline. Hier passiert fast alles. |
| `sw.js` | Service Worker: Offline-Cache + Update-Mechanik. |
| `manifest.json` | PWA-Manifest (Name, Farben, Icons). |
| `logo.svg` | Confetti-Dogs-Logo als Vektor (Quelle von confettidogs.de). |
| `logo-src.png` | Logo in 1024px gerastert (aus `logo.svg`), Quelle für die Icons. |
| `apple-touch-icon.png` / `icon-512.png` / `logo.png` | Generierte Icons (180 / 512 / 256). |
| `make_icon.py` | Erzeugt die drei Icons aus `logo-src.png` (nur Pillow). |
| `make_anleitung.py` | Erzeugt `Installationsanleitung.pdf` (reportlab). |
| `Installationsanleitung.pdf` | Fertige Anleitung zum Weitergeben an die Besitzerin. |
| `KI-BRIEFING.md` | Versendbare Kurz-Einführung für einen neuen Claude-Chat. |

---

## Lokal starten / testen

Die App braucht einen **lokalen Server auf 127.0.0.1**, sonst funktionieren Service Worker und
`localStorage` nicht zuverlässig:

```bash
python3 -m http.server 8080
```

Dann im Browser `http://127.0.0.1:8080/` öffnen. (Reines Öffnen der `index.html` per Doppelklick
/ `file://` geht zum groben Ansehen, aber ohne SW/Storage.)

---

## Datenmodell & Speicherung

- Gespeichert wird **nur lokal** im Browser via `localStorage`, Schlüssel **`sozial-walk`**
  (Konstante `DB` in `index.html`). **Keine Cloud, kein Server, kein Backup, keine PIN** — bewusst.
- Grundzustand: `defState()` → `{ v:2, pup:false, customers:[] }`.
  - `v` = Schema-Version der Daten (aktuell **2**), `pup` = Flag „Update-Glückwunsch nach Neustart zeigen".
- Ein Kunde:
  ```js
  { id, name /*Halter*/, dog /*Hund*/, stamps:[ 'YYYY-MM-DD', … ], done:[ { date, stamps:[…] } ] }
  ```
  - `stamps` = **aktuelle Karte** (max. 5 Einträge, je 1 Stempel mit Datum).
  - Bei „Karte erneuern" wandert die volle Karte nach `done[]` (Archiv) und `stamps` wird geleert.
- Nur **zwei Eingabefelder**: Haltername + Hundename. Mehr wird nicht erhoben (Datensparsamkeit).
- Laden/Speichern: `ld()`/`sv()` (try/catch um JSON), `save()` schreibt den Zustand `S` zurück.

---

## WICHTIG: Warum Updates die Daten NICHT überschreiben

- **App-Code und Nutzerdaten sind komplett getrennt.** Der Service Worker cached nur die
  Code-Dateien (siehe `ASSETS` in `sw.js`) unter dem Namen `CACHE`. Die Kundendaten liegen in
  `localStorage` — davon fasst ein Update **nichts** an. Beim Aktivieren löscht der SW nur
  **alte Code-Caches** (`caches.delete` für alles ≠ aktueller `CACHE`), niemals `localStorage`.
- Beim Start wird additiv migriert:
  ```js
  let S = Object.assign(defState(), ld(DB,{}));          // Defaults + Gespeichertes
  S.customers = (S.customers||[]).map(c => ({ … c.dog||'', c.stamps||[], c.done||c.redeemed||[] }));
  ```
  → Neue Felder bekommen Default-Werte, alte Daten bleiben erhalten (inkl. Umbenennung
  `redeemed` → `done`). **Regeln für künftige Schema-Änderungen:**
  - Nur **additiv** migrieren (fehlende Felder auffüllen), **nie** bestehende Felder verwerfen.
  - **Niemals** `localStorage.removeItem('sozial-walk')` oder `localStorage.clear()` beim Update.
  - Den **Schlüssel `sozial-walk` nicht ändern** (sonst sind alle Daten „weg").
- Einzige Stelle, die bewusst löscht: **`doReset()`** (Einstellungen → „Alle Daten löschen",
  ausdrückliche Nutzeraktion mit Nachfrage).
- **Reale Gefahr ist nicht das Update, sondern iOS:** Löscht die Nutzerin die installierte
  Home-Screen-App, kann iOS den `localStorage` dieser App mitlöschen → vor einem
  Neu-Hinzufügen (z. B. zum Icon-Wechsel) immer erst sichern lassen. **Dafür gibt es seit v7
  „Daten sichern & wiederherstellen"** (Einstellungen → Daten): Kundendaten als JSON-Text
  exportieren/importieren (plus Datei-Download). Beim Wiederherstellen wird der vorherige Stand
  zusätzlich unter dem Schlüssel `sozial-walk-prev` als Sicherheitskopie abgelegt.

---

## Versionierung & Update-Mechanik

- `APP_VERSION` (in `index.html`) und `CACHE = 'sozial-walk-vN'` (in `sw.js`) **immer gemeinsam**
  auf denselben `vN` setzen. Weicht beides ab, erkennt der SW die neue Version nicht sauber.
- `VERSIONS`-Array (in `index.html`): oben neuen Eintrag `{ v, date, notes:[…] }` einfügen.
  `CHANGES = VERSIONS[0].notes` speist die „Das ist neu"-Liste.
- **Icon-Cache-Buster:** Icon-URLs tragen `?v=N` (`<link rel="apple-touch-icon" …?v=N>` in
  `index.html` + `icons[].src` in `manifest.json`). Bei neuem Icon `N` hochzählen.
- **Ablauf eines Updates** (automatisch): SW ist mit `updateViaCache:'none'` registriert →
  neue Version wird gefunden → `promptUpdate()` zeigt „Neue Version verfügbar" → Nutzerin tippt
  „Jetzt aktualisieren" → `S.pup=true; save()` + `postMessage('SKIP_WAITING')` → SW aktiviert →
  `controllerchange` → `location.reload()` → `boot()` sieht `S.pup` → Konfetti + „Update
  installiert! / Das ist neu". Zusätzlich prüft die App bei `visibilitychange` und manuell
  (`checkUpdate()` in den Einstellungen).
- `sw.js`-Fetch ist **cache-first mit `ignoreSearch:true`** → das `?v=N` an Icon-URLs trifft
  trotzdem die gecachte Datei; Offline-Fallback ist `index.html`.

---

## Icons & Logo

- Markenlogo = **einfarbige, gefüllte Hunde-Silhouette mit Konfetti** in Weinrot `#6d2239`.
  Weil einfarbig, kommt es auf eine **weiße Kachel** (auf beerenrotem Grund wäre es unsichtbar).
- `make_icon.py` schneidet das Logo aus `logo-src.png` auf seinen Inhalt zu und setzt es mittig
  auf weiße Kacheln (nur Pillow nötig).
- `logo-src.png` wird aus `logo.svg` erzeugt. Ohne Cairo geht das so (macOS):
  `svglib` (pip) → `renderPDF` → `sips -s format png`. Das ist nur nötig, wenn das **Logo selbst**
  neu kommt; für reine Icon-Anpassungen reicht `make_icon.py`.

---

## Deploy / Hosting

- GitHub: **`25j6jktbgv-create/Sozial-Walk-Tracker`** (öffentlich — nötig für kostenloses
  GitHub Pages). Live-URL: **https://25j6jktbgv-create.github.io/Sozial-Walk-Tracker/**
- Deployen = Änderungen committen und auf `main` pushen. Pages baut automatisch neu (~1–2 Min).
- **Kundendaten liegen NIE im Repo** — nur lokal im Browser des iPhones. Im Repo ist nur Code.
- Mehrere Mitarbeiter: Als „Collaborator" (Settings → Collaborators) mit `Write`-Recht einladen.
  Bei paralleler Arbeit an derselben Datei (fast alles steckt in `index.html`) entweder absprechen
  oder sauber über **Branches + Pull Requests** arbeiten, um Konflikte zu vermeiden.

---

## Geschäftslogik (Regeln der Hundeschule)

- Die Stempelkarte gilt **nur für „Sozial Walk"**: 5 vergünstigte Einheiten, **jeder Walk = 1 Stempel**.
- Bei **5/5 gibt es KEINEN Gratis-Bonus** (die Einheiten waren ja schon vergünstigt) → Karte
  **erneuern** oder auf **Einzelbuchung** umsteigen.
- **Archiv**: volle Karten landen in `done[]`, lassen sich reaktivieren oder löschen.
- **Dashboard (📊 im Header):** Kennzahlen + Balken „Sozial Walks pro Monat" + „länger nicht da"
  (>6 Wochen kein Walk).
- **Einstellungen (⚙️):** Update-Prüfung, Versionsverlauf/„Was ist neu", Daten zurücksetzen.
- Bottom-Sheets per Wisch-nach-unten (oder Tipp daneben) schließbar.

---

## Design / Marke

- App-Thema: Beerenrot/Weinrot **`#7C3447`**, Amber-Akzent **`#E0913E`**, Off-White-Hintergrund
  **`#F6F1EF`**. (Das Logo selbst ist `#6d2239` — nah dran, bewusst nicht exakt dasselbe.)
- Produktname in der App bleibt **„Sozial Walk"**, Untertitel „Stempelkarten · Confetti Dogs".
- **UX-Leitbild: supereasy** — öffnen → Namen antippen → Stempel → fertig. Schnell-Stempel direkt
  in der Liste. Nichts Überflüssiges einbauen.

---

## Konventionen & Grenzen (bitte einhalten)

- Keine zusätzlichen personenbezogenen Daten erheben (nur Halter + Hund).
- Kein Tracking, keine Analytics, keine externen Skripte/CDNs — alles bleibt offline-fähig.
- Deutschsprachige UI, freundlicher, einfacher Ton.
- Änderungen klein und nachvollziehbar halten; im Zweifel die Besitzerin (Anfängerin) nicht mit
  Komplexität überfordern.

---

## Offene Punkte / sinnvolle nächste Schritte

- **Backup/Export: erledigt (v7)** — „Daten sichern & wiederherstellen" in den Einstellungen
  (JSON als Text kopieren/einfügen, Datei-Download, Sicherheitskopie `sozial-walk-prev`).
  Funktionen in `index.html`: `openBackup`/`backupData`/`copyBackup`/`downloadBackup` und
  `openRestore`/`prepRestore`/`askRestore`/`doRestore`. Optional ausbaubar: Erinnerung ans
  Sichern oder Export über den iOS-Teilen-Dialog.
- Untertitel „Stempelkarten · Confetti Dogs" bricht auf sehr schmalen iPhones auf zwei Zeilen
  (kosmetisch; ggf. Schrift minimal verkleinern).
- Produktname „Sozial Walk" wurde beim Rebrand bewusst beibehalten — falls das Angebot umbenannt
  wurde, entsprechend anpassen.
