import json
import re
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
ANCHORS = ROOT / "out" / "anchors"
KEY = re.search(r"sk-free-[\w]+", Path(r"C:\Users\Admin\Desktop\keys.txt").read_text()).group(0)
H = {"Authorization": "Bearer " + KEY}
URL = "https://api.free.ai/v1/image/edit/"
MODEL = "qwen-image-edit"

ASSETS = [
    ("image1_location.png", "viewport_snap_frame_001.png", "Transform this 3D pre-visualization layout into a cinematic live-action film still, 35mm lens. A moody, atmospheric mossy terrarium interior with damp rock walls, volumetric light shafts filtering from above, wet reflective ground textures. Cinematic color grading, photorealistic, shallow depth of field. No low-poly geometry, no CGI, no text, no watermarks."),
    ("image2_hero.png", "viewport_snap_frame_120.png", "Turn the low-poly humanoid proxy in the center of this 3D pre-vis frame into a photorealistic cinematic character reference sheet of a tired male explorer in a rugged worn leather jacket, dusty shirt, practical belt, wind-swept dark hair, determined exhausted expression, full body, neutral standing pose, 35mm film look, soft studio key light, consistent face and costume. No text, no watermarks, no low-poly geometry."),
    ("image3_partner.png", "viewport_snap_frame_240.png", "Turn the low-poly humanoid proxy on the right of this 3D pre-vis frame into a photorealistic cinematic character reference sheet of a female tactical navigator in a utility vest, dark field shirt, headset, practical trousers, focused expression, full body, neutral standing pose, 35mm film look, soft studio key light, consistent face and costume. No text, no watermarks, no low-poly geometry."),
]

selected = [a for a in ASSETS if not sys.argv[1:] or a[0] in sys.argv[1:]]

for name, ref_name, prompt in selected:
    ref = ANCHORS / ref_name
    output = ANCHORS / name
    try:
        with ref.open("rb") as f:
            r = requests.post(URL, headers=H,
                              files={"image": (ref.name, f, "image/png")},
                              data={"prompt": prompt, "operation": "edit", "model": MODEL,
                                    "width": "1344", "height": "768"},
                              timeout=600)
        print("STATUS", name, r.status_code)
        if not r.ok:
            print(json.dumps({"ok": False, "name": name, "error": r.text[:400]}))
            continue
        data = r.json()
        url = data.get("image_url") or data.get("output_url") or (data.get("data") or {}).get("image_url")
        if not url:
            print(json.dumps({"ok": False, "name": name, "error": "no url: " + json.dumps(data)[:400]}))
            continue
        if url.startswith("/"):
            url = "https://api.free.ai" + url
        payload = requests.get(url, timeout=300).content
        output.write_bytes(payload)
        print(json.dumps({"ok": True, "path": str(output), "bytes": len(payload),
                          "usage": data.get("free_ai_usage")}))
    except Exception as e:
        print(json.dumps({"ok": False, "name": name, "error": "%s: %s" % (type(e).__name__, e)}))
