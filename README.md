# SnapLoad – Video & Audio Downloader

Lädt ein YouTube-Video oder nur dessen Tonspur (MP3) mit yt-dlp herunter.

Nur für Inhalte verwenden, die du herunterladen darfst.

## Einrichten

Benötigt Python 3.13.

```sh
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Benutzen

```sh
./start.sh                  # fragt nach der URL und lädt das Video
./start.sh URL              # lädt das Video als MP4
./start.sh URL --audio      # lädt nur den Ton als MP3
```

Die Dateien landen im Ordner `downloads/`.
