# Unternehmensführung · Lern-Sprint

Interaktive Klausurvorbereitung aus einer bereitgestellten zwölfseitigen Zusammenfassung: zehn Kapitel mit Schaubildern, gesprochenen Erklärvideos, Eselsbrücken, 30 Quizfragen und einem ruhigen Podcast (37:30 Minuten; zusätzlich die ursprüngliche 30-Minuten-Fassung).

## Benutzen

`dist/index.html` ist die Startseite. Alle Laufzeitdateien liegen in `dist/`; es gibt keine externen Skripte oder Dienste. Für einen lokalen Webserver:

```sh
python -m http.server 3000 --directory dist
```

Danach `http://localhost:3000` aufrufen. Das Lernpaket kann auf jedem statischen Webhost bereitgestellt werden. Die Sites-Konfiguration liegt in `.openai/hosting.json`.

- Lernpfad: Kapitel werden nach drei richtigen Antworten freigeschaltet.
- Falsche Antworten landen zusätzlich in einer Wiederholungsliste.
- Offene Fragen haben Musterantworten zur Selbstkontrolle; Freitext wird nicht automatisch bewertet.
- Fortschritt und Notizen bleiben im lokalen Speicher dieses Browsers.
- Die ruhigere MP3 in `dist/assets/unternehmensfuehrung-ruhig.mp3` lässt sich herunterladen und offline hören.
- Zehn Eselsbrücken gibt es auf der Webseite und als PDF.

## Inhalte und Herkunft

Grundlage: `Unternehmensführung_Klausurzusammenfassung_v2.pdf`, 12 Seiten, vom Nutzer bereitgestellt. Die ursprüngliche PDF ist nicht Teil dieses öffentlichen Repositories. Seitenverweise stehen in jedem Kapitel. Gewichtung laut Unterlage: Grundlagen 20 Punkte, Managementprozess 30, Planung/Kontrolle 10. Das ist keine unabhängig bestätigte Prüfungszusage.

Die Lerntexte sind neu aufbereitet. Verkürzungen bei Mintzberg, Katz, Weber, Mission/Strategie, Porter und BSC werden auf der Seite „Quelle & Lernhinweise“ erläutert. CampusBike ist ein erfundenes Beispiel. Die Nachrangthemen aus der Unterlage sind als Reserve zusammengefasst.

## Medien

Deutsche synthetische Stimme: Piper / Thorsten medium. Modelldaten: <https://huggingface.co/rhasspy/piper-voices/tree/main/de/de_DE/thorsten/medium>. Sprachdatensatz: <https://github.com/thorstenMueller/Thorsten-Voice> (CC0 laut Model Card). Keine fremden YouTube-Videos, kein Tracking. Videos sind vertonte Lernfolien. Untertitel sind aus dem Skript zeitlich angenähert.

## Prüfen

```sh
node --test tests/progress.test.cjs
node --check dist/app.js
```

## Inhalte ändern und Medien neu erzeugen

Die Kapitelquelle liegt in `content/course.json`. Audio und Schaubilder/Videos werden mit `scripts/make_audio.py` und `scripts/make_visuals.py` erzeugt. Die Skripte benötigen Python, `piper-tts`, Pillow und ffmpeg sowie das Thorsten-Modell als `.media-work/de.onnx` und `.media-work/de.onnx.json`. Roh-Audio bleibt in `.media-work/` und wird nicht eingecheckt. Nach Textänderungen müssen die betroffenen `raw-XX.wav` und `timing-XX.json` dort entfernt werden, damit die Stimme neu erzeugt wird. Erst Audio, dann Visuals erzeugen. Das Audioskript passt die Gesamtlaufzeit mit ffmpeg auf 30 Minuten an und verweigert unvernünftig große Tempoänderungen.

Fertige Medien und `dist/course.js` sind eingecheckt; zum normalen Benutzen ist kein Build nötig.

Die ruhige Fassung verwendet dasselbe Skript bei 20 % geringerem Tempo und 25 % längeren Pausen. Sie ist der Standard im Webseiten-Player; Kapitelmarken und gespeicherte Hörposition werden passend umgerechnet. Die Tonhöhe bleibt erhalten.

## Großes Zusatzquiz

Unter `#quiz` gibt es 60 weitere Fragen (sechs pro Kapitel), sofort frei zugänglich. Wählbar sind 15, 30 oder alle Fragen sowie einzelne Themen. Antwortreihenfolge und Fragen werden gemischt. Erklärungen erscheinen direkt; Auswertung nach Themen, Fehlerwiederholung und Fortsetzen einer Runde werden separat lokal gespeichert. Zusammen mit den Kapitelquizzen umfasst das Paket 90 Fragen. Die Quelle der Zusatzfragen liegt in `content/extra-quiz.py`.
