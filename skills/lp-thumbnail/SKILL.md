---
name: lp-thumbnail
description: Quadratisches Thumbnail der Libertären Partei (LP) aus Textangaben direkt in Canva erstellen, speichern, im Chat zeigen und nach Feedback anpassen. Bei "LP-Thumbnail" oder "Thumbnail für den LP-Anlass".
---

# LP Thumbnail

Aus ein paar Angaben im Chat entsteht ein quadratisches Bild (1200 × 1200) im Look der Libertären Partei. Es liegt als bearbeitbares Design in Canva und wird im Chat gezeigt. Danach folgen Anpassungen, bis es passt.

Abgrenzung: Ideen, Hochformat, Serien und Reels macht `lp-content`. Veröffentlichen macht `lp-post`. Dieser Skill postet nie.

## Ablauf

1. **Angaben lesen.** Bei Anlässen: Art, Titel oder Referent, Datum, Zeiten, Ort, Anmeldung, Bildwunsch. Den Wochentag zum Datum nachrechnen. Fehlt Datum, Ort oder Zeit, nachfragen. Fehlt nur Nebensächliches (Thema, Bild, Schlusssatz), weglassen oder sinnvoll wählen und am Schluss nennen. Keine Platzhalter ins Bild, nichts erfinden.
2. **Vorlage wählen.** Tabelle unten. Mit `search-designs` prüfen, ob es eine neuere passende gibt.
3. **Kopieren** mit `copy-design`. Nie ein bestehendes Design ändern.
4. **Öffnen** mit `read-design` (`open_transaction: true`, mit `thumbnails`). Die Element-IDs jedes Mal frisch auslesen.
5. **Bearbeiten** mit `edit-design-v2`, alles in einem Aufruf: Titel des Designs, Texte an Ort ersetzen (`replace_text`), Schriftgrösse und Abstände, Foto (`update_fill`).
6. **Vorschau ansehen** und mit der Prüfliste abgleichen, nötigenfalls nachbessern.
7. **Speichern** mit `finalize: "commit"`. Eine zusätzliche Freigabe braucht es nicht, weil es eine neue Kopie ist.
8. **Zeigen.** Mit `export-design` als PNG (1200 × 1200) exportieren, herunterladen und im Chat senden. Ist der Download gesperrt, die letzte Vorschau aus Schritt 6 senden (600 × 600) und sagen, dass die volle Grösse in Canva liegt. Dazu den Canva-Link (`edit_url`).
9. **Feedback einholen** und umsetzen, siehe unten.

## Vorlagen

| Zweck | Canva-Design | ID |
|---|---|---|
| Anlass mit Stimmungsbild und QR-Code (Standard) | Glühwein 2026 | `DAHWY1qYo1c` |
| Anlass mit Referat, freigestelltes Porträt auf Gelb, QR-Code | Supporter-Veranstaltung Zanetti 14.01.2027 | `DAHfShD1mA4` |
| Referat mit Porträt im gekippten Foto | LP Stamm David Dürr | `DAHGEPBFyoo` |
| Referat mit freigestelltem Porträt | Christophe Luettmann | `DAHJLEAlAnQ` |
| Libertäre Position | Positionen | `DAHewZjGKpQ` |
| Abstimmungsparolen | Parolen 14.6.2026 | `DAHKUmDV8ns` |

Alle aktuellen Designs: https://www.canva.com/projects/recents. Fehlt die Canva-Verbindung oder der Zugriff auf die LP-Designs, das sagen und `lp-content` mit Format `1x1` anbieten.

## Look

- Weisser Grund, Logo oben links, gelbe Fläche rechts, 11 Grad gekippt, Foto oben darin.
- Gelb `#FFD200`, Schwarz, Weiss. Schrift Nunito. Logo und gelbe Fläche nicht verschieben oder umfärben.
- Bewährte Masse, Text links bei 50:

| Block | Grösse | Oberkante bei 2-zeiligem Titel |
|---|---|---|
| Titel = Name des Anlasses, fett, gelb, am grössten | 74 | 345 |
| Referent, fett, schwarz («mit Referat von …») | 42 | 560 |
| Datum, Zeiten, Ort, je eine Zeile, höchstens 5 | 35 | 650 |
| Zusatztext, wichtigste Angabe fett | 31 | 925 |

- Rangfolge: zuerst der Anlass, dann der Referent, dann Ablauf und Ort. Bei Anlässen ohne Referent gilt die Aufteilung der Glühwein-Vorlage.

- Textzeilen enden vor der gelben Fläche. Lange Zeilen umbrechen oder kürzen, nicht verkleinern.
- Schweizer Rechtschreibung: ss statt ß, «Guillemets», Zeiten als 18:15 Uhr.
- Schluss bei Anlässen: «Es lebe die Freiheit 🔥»

## Bild

1. Von der Person geliefertes oder in Canva vorhandenes LP-Foto. Bei einem Referat ist das Porträt des Referenten die erste Wahl. Fehlt es, danach fragen.
2. Sonst ein neutrales Stimmungsbild ohne Menschen mit `generate-image` (quadratisch, ohne Text und Logos). Im Chat sagen, dass es KI-generiert ist.

Porträts von Referenten nie aus dem Internet holen oder mit KI erzeugen, sondern die Person um ein Foto bitten. Gesicht, Körper und Kleidung nicht verändern. Keine KI-Bilder, die einen bestimmten Ort oder Anlass vortäuschen.

### Porträt einsetzen

1. **Freistellen**, wenn der Hintergrund hell ist, weil er sonst mit dem weissen Grund verschwimmt. `remove-background` braucht Canva Pro. Ohne Pro lokal mit `rembg` (Modell `isnet-general-use`) freistellen und feine Haare am Rand kontrollieren.
2. **Ausrichten.** Der Bildrahmen der Vorlage ist quadratisch und um 10,9 Grad nach links gekippt. Damit die Person gerade steht, sie in einem transparenten Quadrat (1400 × 1400) um 10,9 Grad nach rechts drehen. Über den Haaren Platz lassen, die Kleidung muss die Unterkante des Rahmens ganz füllen. Als PNG speichern.
3. **Hochladen**, siehe unten, und mit `update_fill` in den Rahmen setzen. Den Alternativtext anpassen.

### Bild in Canva hochladen

1. `create-upload-url` und die Datei an diese Adresse senden.
2. Ist diese Verbindung gesperrt, über Claude in Chrome in einem neuen Tab: https://www.canva.com/folder/uploads öffnen, «Neues Element hinzufügen» anklicken, das Dateifeld bei «Dateien hochladen» suchen und mit `file_upload` füllen (höchstens 3,8 MB). Nicht auf «Dateien hochladen» klicken. Den Tab danach schliessen.
3. Die Medien-ID mit `list-folder-items` (Ordner `uploads`, neueste zuerst) holen.
4. Geht beides nicht, die Person bitten, das Bild selbst in Canva hochzuladen.

## Prüfliste

- Alle Angaben der alten Vorlage ersetzt: Rubrik, Titel, Datum, Zeit, Ort, Anmeldung, Foto, Name
- Angaben stimmen mit dem Input überein, Wochentag passt zum Datum
- Nichts abgeschnitten, überdeckt oder über der gelben Fläche
- QR-Code und Webadresse sichtbar, falls in der Vorlage
- Porträt gerade, Kopf nicht angeschnitten, saubere Kanten

Canva meldet bei diesen Vorlagen immer Überlappungen, weil es bei gekippten Flächen mit deren ungedrehten Rahmen rechnet. Zeigt die Vorschau keinen echten Fehler, mit `commit_despite_warnings: true` speichern. Echte Überlappungen zuerst beheben.

## Feedback

- Nach dem Zeigen kurz fragen, was geändert werden soll, und offene Punkte nennen (z. B. fehlendes Porträt oder Thema).
- Änderungen im **selben** Canva-Design vornehmen: neu öffnen, ändern, prüfen, speichern, neu exportieren und zeigen. Nur bei gewünschten Varianten eine weitere Kopie anlegen.
- Nur das Gewünschte ändern. Hat die Person inzwischen selbst in Canva gearbeitet, ihre Änderungen behalten.
- Ist das Bild fertig, `lp-post` für die Veröffentlichung anbieten und KI-Bilder dabei vermerken.
