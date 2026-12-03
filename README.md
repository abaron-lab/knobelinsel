# Knobelinsel

Spielerisches Denktraining für Grundschulkinder (Zahlen-, Buchstaben- und Figurenreihen, Matrizen, Analogien, Figuren-Klassifikation, Raumvorstellung, Gemeinsamkeiten, Wissen, Kopfrechnen, Zahlenvergleich, Wortflüssigkeit).

## Online stellen (GitHub Pages)
1. Alle Dateien dieses Ordners in ein öffentliches Repo hochladen.
2. Settings → Pages → Source: „Deploy from a branch“, Branch `main`, Ordner `/ (root)` → Save.
3. Nach 1–2 Minuten ist die App unter `https://<benutzername>.github.io/<repo>/` erreichbar.

## Auf dem iPhone als App
Link in Safari öffnen → Teilen-Symbol → „Zum Home-Bildschirm“. Danach nur noch über das Symbol spielen – die Home-Bildschirm-App hat einen eigenen Speicher.

Der Spielstand liegt nur auf dem Gerät. Sicherung: Elternbereich → „Fortschritt sichern“.

## Inselmodelle in Blender

`knobelinsel.blend` (Blender 4.3) enthält die Startinsel und eine Sammlung pro Belohnung:

- `NNNN Perlen · …` – Stufen der Perlenkette (25 Stufen bis 3550 Perlen). Jede Stufe wird als
  Gesamtbild gerendert: `assets/island/<Perlenstand>.webp` enthält alle Stufen bis dahin.
- `Sonder <id> · …` – Sonderschätze für Meilensteine. Sie werden als eigene, transparente Ebene
  gerendert (`assets/island/m-<id>.webp`) und in der App über das Inselbild gelegt.

Alle Bilder neu rendern (Kamera und Format WebP 800 × 460 mit Transparenz sind in der Szene eingestellt):

    blender -b knobelinsel.blend -P tools/insel_rendern.py

Einzelnes Bild: `INSEL_NUR=1150` bzw. `INSEL_NUR=m-turtle` davorsetzen.
`tools/inselbelohnungen_bauen.py` hat die Modelle ab 1150 Perlen und die Sonderschätze erzeugt;
es muss nicht erneut ausgeführt werden.

Für die Animationen anschließend die Grundbilder und beweglichen Ebenen exportieren.
Bewegliche Teile: Palmenkronen, Boote, Fahne, Möwen, Sonne, Lagerfeuer, Delfin, Windmühlenflügel,
Heißluftballon und Feuerwerk (Auswahl in `sprites()` in `tools/wind_rendern.py`). Die Sonderschätze
liegen ohnehin auf eigenen Ebenen; ihre Bewegung steht in `MS_MOTION` in `index.html`.
Das Skript benötigt Pillow in Blenders Python-Umgebung. Es schreibt pro Inselstufe einen
WebP-Atlas sowie die gemeinsamen Bildausschnitte und Drehpunkte nach `assets/island/wind/`.

    blender -b knobelinsel.blend --python-exit-code 1 -P tools/wind_rendern.py

Die Treffermasken der Belohnungen nach Änderungen an Szene oder Kamera neu exportieren.

    blender -b knobelinsel.blend --python-exit-code 1 -P tools/insel_treffer_rendern.py
