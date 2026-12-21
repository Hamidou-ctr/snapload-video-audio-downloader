"""YouTube-Downloader mit Menü und Fortschrittsanzeige (yt-dlp + rich).

Nur für Inhalte verwenden, die Sie herunterladen dürfen.

Aufruf:
    ./start.sh                      Menü (auch per Doppelklick auf start.command)
    ./start.sh URL                  lädt das Video als MP4
    ./start.sh URL --audio          lädt nur den Ton als MP3
    ./start.sh URL --hd             lädt bis 1080p (für VLC)
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

import static_ffmpeg
import yt_dlp
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    DownloadColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeRemainingColumn,
    TransferSpeedColumn,
)
from rich.prompt import Prompt
from rich.table import Table

PROJECT_DIR = Path(__file__).resolve().parent
DOWNLOAD_DIR = PROJECT_DIR / "downloads"
TOOLS_DIR = PROJECT_DIR / ".tools"

# Menüauswahl -> (Modus, Symbol, Name, Beschreibung)
MODES = {
    "1": ("video", "🎬", "Video", "MP4, läuft in QuickTime"),
    "2": ("audio", "🎵", "Musik", "nur der Ton als MP3"),
    "3": ("hd", "✨", "HD", "bis 1080p, ggf. mit VLC öffnen"),
}

console = Console()


class Logger:
    """Blendet die Meldungen von yt-dlp aus, zeigt aber Fehler an."""

    def debug(self, message: str) -> None:
        pass

    def info(self, message: str) -> None:
        pass

    def warning(self, message: str) -> None:
        pass

    def error(self, message: str) -> None:
        text = message.split("ERROR:")[-1].strip()
        console.print(f"[red]✗ {escape(text)}[/]")


def setup_local_tools() -> None:
    """Macht ffmpeg und deno aus dem Projektordner nutzbar."""
    os.environ["DENO_DIR"] = str(TOOLS_DIR / "deno-cache")
    venv_bin = str(Path(sys.executable).parent)  # hier liegt deno
    os.environ["PATH"] = venv_bin + os.pathsep + os.environ.get("PATH", "")
    static_ffmpeg.add_paths()


def build_options(mode: str) -> dict:
    """Erstellt die Einstellungen für yt-dlp."""
    suffix = " HD" if mode == "hd" else ""
    options = {
        "outtmpl": str(DOWNLOAD_DIR / f"%(title)s [%(id)s]{suffix}.%(ext)s"),
        "cachedir": str(TOOLS_DIR / "yt-dlp-cache"),
        "noplaylist": True,  # nur das eine Video, nicht die ganze Playlist
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,  # wir zeichnen eigene Balken
        "logger": Logger(),
    }

    if mode == "audio":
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
        if mode == "hd":
            options["format_sort"] = ["res:1080", "acodec:aac"]
        else:
            # H.264 und AAC bevorzugen, damit QuickTime die Datei abspielt
            options["format_sort"] = ["vcodec:h264", "res", "acodec:aac"]

    return options


def show_info(info: dict) -> None:
    """Zeigt Titel, Kanal und Länge des Videos."""
    seconds = int(info.get("duration") or 0)
    length = f"{seconds // 60}:{seconds % 60:02d} min" if seconds else "?"
    table = Table.grid(padding=(0, 2))
    table.add_row("[dim]Titel[/]", f"[bold]{escape(info.get('title') or '?')}[/]")
    table.add_row("[dim]Kanal[/]", escape(info.get("uploader") or "?"))
    table.add_row("[dim]Länge[/]", length)
    console.print(Panel(table, border_style="cyan", expand=False))


def download(url: str, mode: str) -> bool:
    """Lädt die URL herunter. Gibt True zurück, wenn es geklappt hat."""
    DOWNLOAD_DIR.mkdir(exist_ok=True)
    progress = Progress(
        SpinnerColumn(),
        TextColumn("{task.description}"),
        BarColumn(),
        DownloadColumn(),
        TransferSpeedColumn(),
        TimeRemainingColumn(),
        console=console,
    )
    tasks = {}  # Dateiname -> Balken

    def on_progress(status: dict) -> None:
        name = status["filename"]
        if name not in tasks:
            is_audio = status["info_dict"].get("vcodec") == "none"
            tasks[name] = progress.add_task("Ton " if is_audio else "Bild", total=None)
        total = status.get("total_bytes") or status.get("total_bytes_estimate")
        done = status.get("downloaded_bytes")
        if status["status"] == "finished":
            done = total = total or done
        progress.update(tasks[name], total=total, completed=done)

    options = build_options(mode)
    options["progress_hooks"] = [on_progress]

    try:
        with yt_dlp.YoutubeDL(options) as downloader:
            with console.status("[cyan]Suche das Video …"):
                info = downloader.extract_info(url, download=False, process=False)
            if info is None:
                return False
            if info.get("_type") == "playlist":
                console.print("[red]✗ Bitte den Link eines einzelnen Videos angeben.[/]")
                return False
            show_info(info)
            with progress:
                result = downloader.process_ie_result(info, download=True)
    except yt_dlp.utils.DownloadError:
        return False  # die Ursache hat der Logger schon angezeigt

    path = Path(result["requested_downloads"][0]["filepath"])
    size = path.stat().st_size / 1_000_000
    console.print(f"[bold green]✓ Fertig![/] {escape(path.name)} [dim]({size:.0f} MB)[/]")
    return True


def run_menu() -> None:
    """Fragt so lange nach Videos, bis die Eingabe leer bleibt."""
    console.print(
        Panel(
            "[bold magenta]▶  YouTube Downloader[/]\n[dim]Video · Musik · HD[/]",
            border_style="magenta",
            padding=(1, 6),
            expand=False,
        )
    )
    while True:
        console.print("\n[dim]Enter = beenden · o = Download-Ordner öffnen[/]")
        url = Prompt.ask("[bold cyan]🔗 Link einfügen[/]", default="", show_default=False)
        url = url.strip()
        if not url:
            console.print("[magenta]Bis bald! 👋[/]")
            return
        if url.lower() == "o":
            DOWNLOAD_DIR.mkdir(exist_ok=True)
            subprocess.run(["open", str(DOWNLOAD_DIR)], check=False)
            continue

        for key, (_, icon, name, text) in MODES.items():
            console.print(f"  [bold]{key}[/]  {icon} {name:<6} [dim]{text}[/]")
        choice = Prompt.ask("Ihre Wahl", choices=list(MODES), default="1")
        download(url, MODES[choice][0])


def main() -> int:
    parser = argparse.ArgumentParser(description="YouTube-Downloader")
    parser.add_argument("url", nargs="?", help="Adresse des Videos")
    quality = parser.add_mutually_exclusive_group()
    quality.add_argument("--audio", action="store_true", help="nur Ton als MP3")
    quality.add_argument("--hd", action="store_true", help="Video bis 1080p (für VLC)")
    args = parser.parse_args()

    setup_local_tools()
    if shutil.which("ffmpeg") is None:
        console.print("[red]✗ ffmpeg fehlt im Projektordner.[/]")
        return 1

    try:
        if args.url:
            mode = "audio" if args.audio else "hd" if args.hd else "video"
            return 0 if download(args.url.strip(), mode) else 1
        run_menu()
    except (KeyboardInterrupt, EOFError):
        console.print("\n[yellow]Abgebrochen.[/]")
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
