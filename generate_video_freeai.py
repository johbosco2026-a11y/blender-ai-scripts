import base64
import json
import re
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
ANCHORS = OUT / "anchors"
KEY = re.search(r"sk-free-[\w]+", Path(r"C:\Users\Admin\Desktop\keys.txt").read_text()).group(0)
H = {"Authorization": "Bearer " + KEY, "Content-Type": "application/json"}
BASE = "https://api.free.ai"
URL = BASE + "/v1/video/generate/"

PROMPT = """Cinematic 10-second live-action chase. Strict camera blueprint: overhead crane opening descending smoothly into a tracking pan across a tired male explorer and a female tactical navigator fleeing through a mossy terrarium, then panning and tilting upward toward a giant shadowy reptilian creature pursuing them. Wet reflective ground, damp rock walls, volumetric light shafts, photorealistic 35mm film grain, 24 fps. The hero shouts Get us out of here, the partner replies I'm trying, hold on. Do not show text or watermarks."""

ref = ANCHORS / "image1_location.png"
b64 = base64.b64encode(ref.read_bytes()).decode()
payload = {
    "prompt": PROMPT,
    "model": "wan22-ti2v-5b",
    "duration": 5,
    "image_url": "data:image/png;base64," + b64,
}

try:
    r = requests.post(URL, headers=H, json=payload, timeout=120)
    print("STATUS", r.status_code)
    print("BODY", r.text[:1200])
    if r.ok:
        data = r.json()
        job = data.get("job_id") or data.get("id")
        video_url = data.get("video_url") or data.get("output_url")
        if not video_url and job:
            for _ in range(90):
                time.sleep(10)
                s = requests.get(BASE + "/v1/status/%s/" % job, headers=H, timeout=60)
                if not s.ok:
                    print("POLL", s.status_code, s.text[:200])
                    continue
                sd = s.json()
                print("POLLSTATE", json.dumps(sd)[:300])
                video_url = sd.get("video_url") or sd.get("output_url") or (sd.get("result") or {}).get("video_url")
                if sd.get("status") in ("succeeded", "completed", "failed") or video_url:
                    break
        if video_url:
            if video_url.startswith("/"):
                video_url = BASE + video_url
            content = requests.get(video_url, timeout=600).content
            dest = OUT / "renders" / "ai_generated_pass.mp4"
            dest.write_bytes(content)
            print(json.dumps({"ok": True, "path": str(dest), "bytes": len(content)}))
        else:
            print(json.dumps({"ok": False, "error": "no video url"}))
except Exception as e:
    print(json.dumps({"ok": False, "error": "%s: %s" % (type(e).__name__, e)}))
