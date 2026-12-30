import base64
import json
import re
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
ANCHORS = ROOT / "out" / "anchors"
KEY = re.search(r"sk_[A-Za-z0-9]+", Path(r"C:\Users\Admin\Desktop\keys.txt").read_text().splitlines()[0]).group(0)
MODEL = "google/gemini-3.1-flash-lite-image"
URL = "https://gen.pollinations.ai/v1/images/edits"

ASSETS = [
    ("image1_location.png", "Transform this 3D pre-visualization layout into a cinematic live-action film still, 2K resolution, 35mm lens. A moody, atmospheric mossy terrarium interior with damp rock walls, volumetric light shafts filtering from above, wet reflective ground textures. Cinematic color grading, photorealistic, shallow depth of field. No low-poly geometry, no CGI, no text, no watermarks."),
    ("image2_hero.png", "Turn the low-poly humanoid proxy in the center of this 3D pre-vis frame into a photorealistic cinematic character reference sheet of a tired male explorer in a rugged worn leather jacket, dusty shirt, practical belt, wind-swept dark hair, determined exhausted expression, full body, neutral standing pose, 35mm film look, soft studio key light, 2K, consistent face and costume across views. No text, no watermarks, no low-poly geometry."),
    ("image3_partner.png", "Turn the low-poly humanoid proxy on the right of this 3D pre-vis frame into a photorealistic cinematic character reference sheet of a female tactical navigator in a utility vest, dark field shirt, headset, practical trousers, focused expression, full body, neutral standing pose, 35mm film look, soft studio key light, 2K, consistent face and costume across views. No text, no watermarks, no low-poly geometry."),
]

selected = [a for a in ASSETS if not sys.argv[1:] or a[0] in sys.argv[1:]]
ref = ANCHORS / "viewport_snap_frame_120.png"

for name, prompt in selected:
    output = ANCHORS / name
    try:
        with ref.open("rb") as f:
            r = requests.post(URL,
                              headers={"Authorization": "Bearer " + KEY},
                              files={"image": (ref.name, f, "image/png")},
                              data={"model": MODEL, "prompt": prompt, "size": "1024x576", "n": "1"},
                              timeout=300)
        if not r.ok:
            print(json.dumps({"ok": False, "name": name, "status": r.status_code, "error": r.text[:300]}))
            continue
        data = r.json()
        item = data["data"][0]
        payload = base64.b64decode(item.get("b64_json") or "") if item.get("b64_json") else requests.get(item["url"], timeout=120).content
        output.write_bytes(payload)
        print(json.dumps({"ok": True, "path": str(output), "bytes": len(payload)}))
    except Exception as e:
        print(json.dumps({"ok": False, "name": name, "error": "%s: %s" % (type(e).__name__, e)}))
