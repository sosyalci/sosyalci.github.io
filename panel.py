import os
import json
import shutil
import subprocess
import base64
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse

PORT = 8055
BASE_DIR = os.getcwd()
AUDIO_DIR = os.path.join(BASE_DIR, "audio")
COVERS_DIR = os.path.join(BASE_DIR, "covers")
LYRICS_DIR = os.path.join(BASE_DIR, "lyrics")
DATA_FILE = os.path.join(BASE_DIR, "panel_tracks.json")

for d in (AUDIO_DIR, COVERS_DIR, LYRICS_DIR):
    os.makedirs(d, exist_ok=True)

def load_tracks():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_tracks(tracks):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(tracks, f, ensure_ascii=False, indent=2)

class PanelHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            self.path = "/panel.html"
        elif path == "/api/tracks":
            tracks = load_tracks()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(tracks, ensure_ascii=False).encode("utf-8"))
            return
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        data = json.loads(body) if body else {}

        if path == "/api/save_track":
            tracks = load_tracks()
            slug = data["slug"].strip()

            # Kapak dosyasi kaydet
            cover_path = data.get("existing_cover", "")
            if data.get("cover_b64") and data.get("cover_name"):
                ext = os.path.splitext(data["cover_name"])[1].lower() or ".jpg"
                fname = f"{slug}{ext}"
                with open(os.path.join(COVERS_DIR, fname), "wb") as f:
                    f.write(base64.b64decode(data["cover_b64"].split(",", 1)[1]))
                cover_path = f"covers/{fname}"

            # Ses dosyasi kaydet
            audio_path = data.get("existing_audio", "")
            if data.get("audio_b64") and data.get("audio_name"):
                ext = os.path.splitext(data["audio_name"])[1].lower() or ".mp3"
                fname = f"{slug}{ext}"
                with open(os.path.join(AUDIO_DIR, fname), "wb") as f:
                    f.write(base64.b64decode(data["audio_b64"].split(",", 1)[1]))
                audio_path = f"audio/{fname}"

            # Soz dosyasi kaydet
            lyrics_text = data.get("lyrics", "")
            lyrics_file = f"{slug}.txt"
            with open(os.path.join(LYRICS_DIR, lyrics_file), "w", encoding="utf-8") as f:
                f.write(lyrics_text)

            entry = {
                "slug": slug,
                "title": data["title"],
                "subtitle": data.get("subtitle", ""),
                "duration": data.get("duration", ""),
                "youtube": data.get("youtube", ""),
                "cover": cover_path,
                "audio": audio_path,
                "lyrics": f"lyrics/{lyrics_file}",
                "lyrics_text": lyrics_text,
            }

            idx = next((i for i, t in enumerate(tracks) if t["slug"] == slug), None)
            if idx is not None:
                tracks[idx] = entry
            else:
                tracks.insert(0, entry)

            save_tracks(tracks)
            self._json_ok({"status": "ok", "tracks": tracks})
            return

        if path == "/api/delete_track":
            slug = data.get("slug")
            tracks = [t for t in load_tracks() if t["slug"] != slug]
            save_tracks(tracks)
            self._json_ok({"status": "ok", "tracks": tracks})
            return

        if path == "/api/publish":
            try:
                subprocess.check_call(["git", "add", "."], cwd=BASE_DIR)
                subprocess.check_call(["git", "commit", "-m", "Panel guncellemesi"], cwd=BASE_DIR)
                subprocess.check_call(["git", "push"], cwd=BASE_DIR)
                self._json_ok({"status": "ok", "message": "GitHub'a gonderildi. Birazdan myfisilti.prod.page guncellenir."})
            except subprocess.CalledProcessError as e:
                self._json_ok({"status": "error", "message": f"Git hatasi: {e}"}, code=500)
            return

    def _json_ok(self, payload, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(payload, ensure_ascii=False).encode("utf-8"))

if __name__ == "__main__":
    print(f"Fisilti Panel calisiyor: http://127.0.0.1:{PORT}")
    HTTPServer(("127.0.0.1", PORT), PanelHandler).serve_forever()
