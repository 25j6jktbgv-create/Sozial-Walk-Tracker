# KI-Briefing: „Sozial Walk · Stempelkarten" (Confetti Dogs)

**Lies das zuerst, bevor du an diesem Projekt arbeitest.** Diese Datei bringt dich (eine neue
Claude-Session) in wenigen Minuten auf Stand. Die ausführliche Referenz liegt im Repo in
**`CLAUDE.md`** — wenn du Zugriff auf die Dateien hast, lies auch die.

---

## Was ist das Projekt?

Eine kleine **PWA (installierbare Web-App)** für die mobile Hundeschule **Confetti Dogs**
(confettidogs.de, vormals „Hundetraining Susi Zednik"). Sie ersetzt Papier-Stempelkarten:
pro Kunde eine digitale Karte mit **5 vergünstigten „Sozial-Walk"-Einheiten**, jeder Walk = 1 Stempel.

- **Technik:** Eine einzige `index.html` (HTML + CSS + JavaScript inline), dazu `sw.js`
  (Service Worker) und `manifest.json`. **Kein Build, kein Framework, keine npm-Pakete.**
- **Läuft** offline, wird aufs iPhone als Home-Screen-App gelegt.
- **Besitzerin ist Programmier-Anfängerin** → alles bewusst **einfach, minimal und robust** halten.
- **Code liegt auf GitHub:** `25j6jktbgv-create/Sozial-Walk-Tracker` (öffentlich),
  live unter **https://25j6jktbgv-create.github.io/Sozial-Walk-Tracker/** (GitHub Pages).

---

## Die wichtigsten Regeln (unbedingt beachten)

1. **Versionsnummer bei jedem Deploy an ZWEI Stellen synchron erhöhen** — sonst bricht die
   Update-Erkennung:
   - `APP_VERSION = 'vN'` in `index.html`
   - `CACHE = 'sozial-walk-vN'` in `sw.js`
   - Dazu oben im `VERSIONS`-Array (in `index.html`) einen neuen Eintrag ergänzen
     (`{ v, date, notes:[…] }`). Das speist die „Das ist neu"-Anzeige.

2. **Nutzerdaten NIEMALS verlieren.** Die Kundendaten liegen im **`localStorage`** des Browsers
   unter dem Schlüssel **`sozial-walk`** — nur auf dem Gerät, keine Cloud, kein Backup.
   - App-Code (im Service-Worker-Cache) und Daten (localStorage) sind **getrennt**: Ein Update
     tauscht nur den Code aus und fasst die Daten **nicht** an.
   - Schema-Änderungen nur **additiv** (fehlende Felder auffüllen). **Nie** `localStorage` beim
     Update löschen, **nie** den Schlüssel `sozial-walk` umbenennen.
   - Es gibt **kein Export/Backup** → die reale Gefahr ist, dass iOS beim **Löschen der
     Home-Screen-App** die Daten mitlöscht. Darauf vor solchen Aktionen hinweisen.

3. **Single-File bleibt Single-File.** Keine Frameworks/Build-Schritte einführen.

4. **Deploy = `git commit` + `git push` auf `main`.** GitHub Pages baut automatisch neu (~1–2 Min).
   Kein separater Deploy-Schritt. Kundendaten liegen nie im Repo.

5. **Icon/Logo geändert?** Den Cache-Buster `?v=N` an den Icon-URLs (`index.html`-Links +
   `manifest.json`) hochzählen. iOS friert das Home-Screen-Icon ein → der Nutzerin sagen: App
   entfernen und über Safari neu „Zum Home-Bildschirm" hinzufügen. Icons neu erzeugen mit
   `python3 make_icon.py` (und die Anleitung mit `python3 make_anleitung.py`).

---

## Datenmodell (kurz)

```js
localStorage['sozial-walk'] = {
  v: 2,            // Schema-Version
  pup: false,      // "zeig Update-Glückwunsch nach Neustart"
  customers: [
    {
      id, name,    // name = Halter
      dog,         // Hundename
      stamps: ['YYYY-MM-DD', …],       // aktuelle Karte, max. 5
      done:   [ { date, stamps:[…] } ] // volle/erneuerte Karten (Archiv)
    }
  ]
}
```
Geschäftsregel: Bei 5/5 **kein** Gratis-Bonus → Karte erneuern (wandert nach `done`, `stamps` leeren)
oder Einzelbuchung.

---

## Lokal testen

```bash
python3 -m http.server 8080
```
Dann `http://127.0.0.1:8080/` öffnen (ein echter Server auf 127.0.0.1 ist nötig, damit Service
Worker und localStorage funktionieren).

---

## Typische Aufgaben

- **Funktion/Feature ändern:** in `index.html` (dort steckt die ganze Logik + UI + Styles).
- **Danach deployen:** Version an beiden Stellen hochzählen, VERSIONS-Eintrag, `commit` + `push` auf `main`.
- **Logo-/Icon-Änderung:** `make_icon.py` (Icons) bzw. neues `logo.svg` → `logo-src.png`, `?v=` hochzählen.
- **Anleitung-PDF neu bauen:** `python3 make_anleitung.py` (braucht `reportlab`).

---

## Ton & Grenzen

Deutschsprachige, freundliche, einfache UI. Keine zusätzlichen personenbezogenen Daten (nur
Halter + Hund), kein Tracking, keine externen Skripte. Änderungen klein und nachvollziehbar halten
und die Anfängerin nicht mit Komplexität überfordern.

> Volle Details, inkl. exakter Update-Mechanik und Migrations-Regeln, stehen in **`CLAUDE.md`** im Repo.
