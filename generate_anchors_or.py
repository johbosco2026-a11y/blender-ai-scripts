import base64
import json
import re
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
ANCHORS = ROOT / "out" / "anchors"
KEYFILE = Path(r"C:\Users\Admin\Desktop\keys.txt")
KEY = re.search(r"sk-or-v1-[\w]+", KEYFILE.read_text()).group(0)
URL = "https://openrouter.ai/api/v1/chat/completions"
MODELS = ["google/gemini-3.1-flash-lite-image", "google/gemini-3.1-flash-image", "google/gemini-2.5-flash-image"]

ASSETS = [
    ("image1_location.png", "Transform this 3D pre-visualization layout into a cinematic live-action film still, 2K resolution, 35mm lens. A moody, atmospheric mossy terrarium interior with damp rock walls, volumetric light shafts filtering from above, wet reflective ground textures. Cinematic color grading, photorealistic, shallow depth of field. No low-poly geometry, no CGI, no text, no watermarks."),
    ("image2_hero.png", "Turn the low-poly humanoid proxy in the center of this 3D pre-vis frame into a photorealistic cinematic character reference sheet of a tired male explorer in a rugged worn leather jacket, dusty shirt, practical belt, wind-swept dark hair, determined exhausted expression, full body, neutral standing pose, 35mm film look, soft studio key light, 2K, consistent face and costume across views. No text, no watermarks, no low-poly geometry."),
    ("image3_partner.png", "Turn the low-poly humanoid proxy on the right of this 3D pre-vis frame into a photorealistic cinematic character reference sheet of a female tactical navigator in a utility vest, dark field shirt, headset, practical trousers, focused expression, full body, neutral standing pose, 35mm film look, soft studio key light, 2K, consistent face and costume across views. No text, no watermarks, no low-poly geometry."),
]

ref_b64 = base64.b64encode((ANCHORS / "viewport_snap_frame_120.png").read_bytes()).decode()
selected = [a for a in ASSETS if not sys.argv[1:] or a[0] in sys.argv[1:]]

for name, prompt in selected:
    output = ANCHORS / name
    started = time.time()
    last_error = None
    for model in MODELS:
        body = {
            "model": model,
            "messages": [{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": "data:image/png;base64," + ref_b64}},
                ],
            }],
            "modalities": ["image", "text"],
            "max_tokens": 2048,
        }
        try:
            r = requests.post(URL, headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"},
                              json=body, timeout=180)
            if not r.ok:
                last_error = "%s %s" % (r.status_code, r.text[:160])
                continue
            data = r.json()
            msg = data["choices"][0]["message"]
            images = msg.get("images") or []
            if not images:
                last_error = "no images: %s" % json.dumps(msg)[:160]
                continue
            url = images[0]["image_url"]["url"]
            if url.startswith("data:"):
                payload = base64.b64decode(url.split(",", 1)[1])
            else:
                payload = requests.get(url, timeout=120).content
            output.write_bytes(payload)
            print(json.dumps({"ok": True, "path": str(output), "model": model, "bytes": len(payload),
                              "seconds": round(time.time() - started, 1),
                              "usage": data.get("usage", {})}))
            break
        except Exception as e:
            last_error = "%s: %s" % (type(e).__name__, e)
    if not output.exists():
        print(json.dumps({"ok": False, "name": name, "error": last_error}))
