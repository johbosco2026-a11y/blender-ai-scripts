import json
import re
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "out" / "audio"
AUDIO.mkdir(parents=True, exist_ok=True)
KEY = re.search(r"sk-free-[\w]+", Path(r"C:\Users\Admin\Desktop\keys.txt").read_text()).group(0)
H = {"Authorization": "Bearer " + KEY, "Content-Type": "application/json"}
URL = "https://api.free.ai/v1/tts/"

LINES = [
    ("audio1_hero.wav", "Get us out of here!", "adam"),
    ("audio2_partner.wav", "I'm trying, hold on!", "sarah"),
]

for name, text, voice in LINES:
    try:
        r = requests.post(URL, headers=H, json={"text": text, "voice": voice, "model": "kokoro"}, timeout=300)
        print("STATUS", name, r.status_code)
        if not r.ok:
            print(json.dumps({"ok": False, "name": name, "error": r.text[:300]}))
            continue
        data = r.json()
        url = data.get("audio_url") or data.get("output_url")
        if not url:
            print(json.dumps({"ok": False, "name": name, "error": "no url: " + json.dumps(data)[:200]}))
            continue
        if url.startswith("/"):
            url = "https://api.free.ai" + url
        payload = requests.get(url, timeout=300).content
        (AUDIO / name).write_bytes(payload)
        print(json.dumps({"ok": True, "path": str(AUDIO / name), "bytes": len(payload)}))
    except Exception as e:
        print(json.dumps({"ok": False, "name": name, "error": "%s: %s" % (type(e).__name__, e)}))
