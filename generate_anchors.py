import io
import json
import re
import sys
import time
from pathlib import Path

from google import genai
from google.genai import types
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ANCHORS = ROOT / "out" / "anchors"
KEYFILE = Path(r"C:\Users\Admin\Desktop\keys2.txt")
KEYS = re.findall(r"AIza[\w-]+", KEYFILE.read_text())
MODELS = ["gemini-3.1-flash-lite-image", "gemini-3.1-flash-image", "gemini-2.5-flash-image"]

REF = ANCHORS / "viewport_snap_frame_120.png"
ASSETS = [
    {
        "name": "image1_location.png",
        "prompt": "Transform this 3D pre-visualization layout into a cinematic live-action film still, 2K resolution, 35mm lens. A moody, atmospheric mossy terrarium interior with damp rock walls, volumetric light shafts filtering from above, wet reflective ground textures. Cinematic color grading, photorealistic, shallow depth of field. No low-poly geometry, no CGI, no text, no watermarks.",
    },
    {
        "name": "image2_hero.png",
        "prompt": "Turn the low-poly humanoid proxy in the center of this 3D pre-vis frame into a photorealistic cinematic character reference sheet of a tired male explorer in a rugged worn leather jacket, dusty shirt, practical belt, wind-swept dark hair, determined exhausted expression, full body, neutral standing pose, 35mm film look, soft studio key light, 2K, consistent face and costume across views. No text, no watermarks, no low-poly geometry.",
    },
    {
        "name": "image3_partner.png",
        "prompt": "Turn the low-poly humanoid proxy on the right of this 3D pre-vis frame into a photorealistic cinematic character reference sheet of a female tactical navigator in a utility vest, dark field shirt, headset, practical trousers, focused expression, full body, neutral standing pose, 35mm film look, soft studio key light, 2K, consistent face and costume across views. No text, no watermarks, no low-poly geometry.",
    },
]

for asset in ASSETS:
    output = ANCHORS / asset["name"]
    if output.exists() and "--force" not in sys.argv:
        print(json.dumps({"ok": True, "path": str(output), "skipped": True}))
        continue
    errors = []
    for ki, key in enumerate(KEYS):
        client = genai.Client(api_key=key)
        for model in MODELS:
            started = time.time()
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=[types.Part.from_bytes(data=REF.read_bytes(), mime_type="image/png"), asset["prompt"]],
                    config=types.GenerateContentConfig(
                        response_modalities=["IMAGE"],
                        image_config=types.ImageConfig(image_size="2K", aspect_ratio="16:9"),
                    ),
                )
                image_part = next((p for p in (response.parts or []) if p.inline_data is not None), None)
                if image_part is None:
                    reason = response.candidates[0].finish_reason if response.candidates else "unknown"
                    errors.append("key%d/%s blocked:%s" % (ki, model, reason))
                    continue
                img = Image.open(io.BytesIO(image_part.inline_data.data))
                img.save(output, format="PNG")
                print(json.dumps({"ok": True, "path": str(output), "model": model, "key_index": ki,
                                  "size": list(img.size), "seconds": round(time.time() - started, 1)}))
                break
            except Exception as e:
                code = getattr(e, "code", None) or type(e).__name__
                errors.append("key%d/%s %s" % (ki, model, code))
        if output.exists():
            break
    if not output.exists():
        print(json.dumps({"ok": False, "name": asset["name"], "attempts": errors}))
