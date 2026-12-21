"""Lädt ein YouTube-Video oder nur dessen Tonspur (MP3) mit yt-dlp herunter.

Nur für Inhalte verwenden, die Sie herunterladen dürfen.

Aufruf:
    ./start.sh                      fragt nach der URL und lädt das Video
    ./start.sh URL                  lädt das Video als MP4
    ./start.sh URL --audio          lädt nur den Ton als MP3
    ./start.sh URL --hd             lädt bis 1080p (für VLC)
"""

import argparse
import os
import shutil
import sys
from pathlib import Path

import static_ffmpeg
import yt_dlp

PROJECT_DIR = Path(__file__).resolve().parent
DOWNLOAD_DIR = PROJECT_DIR / "downloads"
TOOLS_DIR = PROJECT_DIR / ".tools"


def setup_local_tools() -> None:
    """Macht ffmpeg und deno aus dem Projektordner nutzbar."""
    os.environ["DENO_DIR"] = str(TOOLS_DIR / "deno-cache")
    venv_bin = str(Path(sys.executable).parent)  # hier liegt deno
    os.environ["PATH"] = venv_bin + os.pathsep + os.environ.get("PATH", "")
    static_ffmpeg.add_paths()


def build_options(audio_only: bool, hd: bool = False) -> dict:
    """Erstellt die Einstellungen für yt-dlp."""
    options = {
        "outtmpl": str(DOWNLOAD_DIR / "%(title)s [%(id)s].%(ext)s"),
        "cachedir": str(TOOLS_DIR / "yt-dlp-cache"),
        "noplaylist": True,  # nur das eine Video, nicht die ganze Playlist
    }

    if audio_only:
        options["format"] = "bestaudio/best"
        options["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ]
    else:
        # Beste Bild- und Tonspur zusammenfügen, sonst beste fertige Datei
        options["format"] = "bestvideo+bestaudio/best"
        options["merge_output_format"] = "mp4"
        if hd:
            # Bis 1080p, auch als AV1 oder VP9 (dafür ggf. VLC nötig)
            options["format_sort"] = ["res:1080", "acodec:aac"]
            # Eigener Name, damit eine vorhandene Datei nicht im Weg ist
            options["outtmpl"] = str(DOWNLOAD_DIR / "%(title)s [%(id)s] HD.%(ext)s")
        else:
            # H.264 und AAC bevorzugen, damit QuickTime die Datei abspielt
            options["format_sort"] = ["vcodec:h264", "res", "acodec:aac"]

    return options


def download(url: str, audio_only: bool = False, hd: bool = False) -> None:
    """Lädt die angegebene URL in den Ordner 'downloads'."""
    DOWNLOAD_DIR.mkdir(exist_ok=True)
    with yt_dlp.YoutubeDL(build_options(audio_only, hd)) as downloader:
        downloader.download([url])


def main() -> int:
    parser = argparse.ArgumentParser(description="YouTube-Downloader")
    parser.add_argument("url", nargs="?", help="Adresse des Videos")
    quality = parser.add_mutually_exclusive_group()
    quality.add_argument("--audio", action="store_true", help="nur Ton als MP3")
    quality.add_argument("--hd", action="store_true", help="Video bis 1080p (für VLC)")
    args = parser.parse_args()

    setup_local_tools()
    if shutil.which("ffmpeg") is None:
        print("Fehler: ffmpeg fehlt im Projektordner.", file=sys.stderr)
        return 1

    url = (args.url or input("YouTube-URL: ")).strip()
    if not url:
        print("Fehler: Keine URL eingegeben.", file=sys.stderr)
        return 1

    try:
        download(url, audio_only=args.audio, hd=args.hd)
    except yt_dlp.utils.DownloadError:
        # yt-dlp hat die genaue Ursache bereits ausgegeben
        print("Download fehlgeschlagen.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nAbgebrochen.", file=sys.stderr)
        return 130

    print(f"Fertig. Gespeichert in: {DOWNLOAD_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
