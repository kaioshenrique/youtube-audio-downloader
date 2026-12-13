#!/usr/bin/env python3
"""
YT Audio Local - baixa o áudio de um link do YouTube em MP3 ou WAV.
Roda 100% na sua máquina: http://127.0.0.1:8765

Requisitos: Python 3.9+, yt-dlp (pip) e ffmpeg (instalado no sistema).
Use apenas para conteúdo que você tem direito de baixar/usar.
"""
import json
import threading
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, quote, urlsplit

import yt_dlp

HOST, PORT = "127.0.0.1", 8765
DOWNLOAD_DIR = Path(__file__).resolve().parent / "downloads"
DOWNLOAD_DIR.mkdir(exist_ok=True)

JOBS = {}          # job_id -> dict
LOCK = threading.Lock()

YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com",
                 "music.youtube.com", "youtu.be"}


def is_youtube_url(url):
    try:
        parsed = urlsplit(url)
        return (
            parsed.scheme.lower() == "https"
            and parsed.hostname in YOUTUBE_HOSTS
            and parsed.username is None
            and parsed.password is None
            and parsed.port in (None, 443)
        )
    except ValueError:
        return False


def run_job(job_id, url, fmt, quality):
    job = JOBS[job_id]

    def hook(d):
        info = d.get("info_dict") or {}
        if info.get("title"):
            job["title"] = info["title"]
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            if total:
                job["progress"] = round(d.get("downloaded_bytes", 0) / total * 90, 1)
            job["status"] = "baixando"
        elif d["status"] == "finished":
            job["progress"] = 90
            job["status"] = "convertendo"

    post = {"key": "FFmpegExtractAudio", "preferredcodec": fmt}
    if fmt == "mp3":
        post["preferredquality"] = quality  # kbps

    opts = {
        "format": "bestaudio/best",
        "outtmpl": str(DOWNLOAD_DIR / "%(title)s.%(ext)s"),
        "noplaylist": True,
        "restrictfilenames": False,
        "windowsfilenames": True,
        "quiet": True,
        "no_warnings": True,
        "progress_hooks": [hook],
        "postprocessors": [post],
    }

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            path = Path(ydl.prepare_filename(info)).with_suffix("." + fmt)
        job["title"] = info.get("title", path.stem)
        job["file"] = path.name
        job["progress"] = 100
        job["status"] = "pronto"
    except Exception as e:  # noqa: BLE001
        job["status"] = "erro"
        job["error"] = str(e).replace("ERROR: ", "")[:300]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            with open("templates/index.html", "r", encoding="utf-8") as f:
                content = f.read()
            self._send(200, content, "text/html; charset=utf-8")
        elif self.path == "/api/jobs":
            with LOCK:
                jobs = list(JOBS.values())[::-1]
            self._send(200, json.dumps(jobs))
        elif self.path.startswith("/files/"):
            name = Path(unquote(self.path[len("/files/"):])).name  # evita path traversal
            f = DOWNLOAD_DIR / name
            if not f.is_file():
                return self._send(404, "{}")
            data = f.read_bytes()
            ctype = "audio/mpeg" if f.suffix == ".mp3" else "audio/wav"
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + quote(f.name))
            self.end_headers()
            self.wfile.write(data)
        else:
            self._send(404, "{}")

    def do_POST(self):
        if self.path != "/api/download":
            return self._send(404, "{}")
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length) or b"{}")
        except Exception:  # noqa: BLE001
            return self._send(400, json.dumps({"error": "JSON inválido"}))

        url = str(body.get("url", "")).strip()
        fmt = body.get("format", "mp3")
        quality = str(body.get("quality", "320"))
        if not is_youtube_url(url):
            return self._send(400, json.dumps({"error": "Use um link HTTPS válido do YouTube"}))
        if fmt not in ("mp3", "wav"):
            return self._send(400, json.dumps({"error": "Formato inválido"}))
        if quality not in ("128", "192", "320"):
            quality = "320"

        job_id = uuid.uuid4().hex[:8]
        with LOCK:
            JOBS[job_id] = {"id": job_id, "url": url, "title": "", "status": "na fila",
                            "progress": 0, "file": None, "error": None}
        threading.Thread(target=run_job, args=(job_id, url, fmt, quality), daemon=True).start()
        self._send(200, json.dumps({"id": job_id}))


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    url = f"http://{HOST}:{PORT}"
    print(f"YT Audio Local rodando em {url}  (Ctrl+C para sair)")
    print(f"Arquivos salvos em: {DOWNLOAD_DIR}")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
