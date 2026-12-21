# SnapLoad – Video & Audio Downloader

Ein kleiner YouTube-Downloader für das Terminal unter macOS. Link einfügen, Format wählen, fertig.

> **Hinweis:** Lade nur Inhalte herunter, die du herunterladen darfst, zum Beispiel eigene Videos oder frei lizenzierte Werke. Die Nutzungsbedingungen von YouTube untersagen Downloads grundsätzlich.

## Funktionen

- 🎬 **Video** als MP4 (H.264 bevorzugt, läuft in QuickTime)
- 🎵 **Musik** als MP3 (192 kbit/s)
- ✨ **HD** bis 1080p
- 📋 Titel, Kanal und Länge vor dem Download
- 📊 Fortschrittsbalken mit Geschwindigkeit und Restzeit
- 🖱️ Start per Doppelklick

## Einrichten

Du brauchst **Python 3.13** und eine Internetverbindung. Führe im Projektordner aus:

```sh
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

`yt-dlp`, `deno` und `ffmpeg` landen in `.venv`, du musst sie nicht einzeln installieren. `ffmpeg` wird beim ersten Start heruntergeladen (über das Paket `static-ffmpeg`).

## Benutzen

### Mit Menü

Doppelklicke im Finder auf `start.command` oder starte im Terminal:

```sh
./start.sh
```

1. Link einfügen (**Cmd + V**) und **Enter** drücken.
2. Format wählen: **1** Video, **2** Musik, **3** HD.
3. Danach den nächsten Link einfügen oder mit **Enter** beenden.

Mit **o** öffnest du den Download-Ordner, mit **Ctrl + C** brichst du ab.

### Direkt per Befehl

```sh
./start.sh "URL"            # Video als MP4
./start.sh "URL" --audio    # nur Ton als MP3
./start.sh "URL" --hd       # Video bis 1080p
```

Setze die URL in Anführungszeichen, sonst interpretiert das Terminal Zeichen wie `?` und `&`.

Die Dateien landen im Ordner `downloads/`.

## Video oder HD?

| Auswahl | Auflösung | Abspielen |
|---|---|---|
| Video | die beste in H.264 verfügbare, teils nur 720p | QuickTime und praktisch jedes andere Programm |
| HD | bis 1080p, auch AV1 oder VP9 | eventuell nur mit [VLC](https://www.videolan.org/vlc/) |

## Probleme lösen

| Problem | Lösung |
|---|---|
| Download schlägt plötzlich fehl | `yt-dlp` aktualisieren (siehe unten) |
| `WARNING: Unknown codec ...` | Kann ignoriert werden, wenn danach `Fertig!` erscheint |
| Video hat nur Ton oder lässt sich nicht öffnen | Mit VLC öffnen oder ohne `--hd` neu laden |
| `.venv/bin/python: No such file or directory` | Einrichtung erneut ausführen |
| Fehler nach dem Verschieben des Ordners | `.venv` löschen und neu einrichten |

YouTube ändert sich häufig. So aktualisierst du `yt-dlp`:

```sh
.venv/bin/pip install -U "yt-dlp[default]"
```

Wurde `.venv` mit [uv](https://docs.astral.sh/uv/) erstellt, gibt es darin kein `pip`. Liegt `uv` im Ordner `.tools`, nimm stattdessen:

```sh
.tools/boot/bin/uv pip install --cache-dir .tools/uv-cache --python .venv/bin/python -U "yt-dlp[default]"
```

## Projektaufbau

| Datei | Zweck |
|---|---|
| `main.py` | das Programm |
| `start.sh` | Start im Terminal |
| `start.command` | Start per Doppelklick |
| `requirements.txt` | benötigte Python-Pakete |
| `downloads/` | heruntergeladene Dateien (nicht in Git) |
