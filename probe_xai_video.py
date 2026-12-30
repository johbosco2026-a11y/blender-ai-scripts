import base64
import re
import sys
from pathlib import Path

from xai_sdk import Client

KEYS = re.findall(r"AQ\.[\w-]+", Path(r"C:\Users\Admin\Desktop\keys2.txt").read_text())
REF = Path(r"C:\Users\Admin\Documents\kangawa\pipeline\repo 2\blender-ai-video-workflow\out\anchors\image1_location.png")
b64 = base64.b64encode(REF.read_bytes()).decode()

for i, key in enumerate(KEYS):
    try:
        client = Client(api_key=key)
        print("CLIENT", i, [a for a in dir(client) if not a.startswith("_")])
        resp = client.video.generate(
            prompt="Cinematic shot of a mossy terrarium, camera slowly descending, photorealistic 35mm.",
            model="grok-imagine-video-1.5",
            image_url="data:image/png;base64," + b64,
            duration=1,
            aspect_ratio="16:9",
            resolution="480p",
            generate_audio=False,
        )
        print("SUCCESS", i, getattr(resp, "url", None), "cost", getattr(resp, "cost_usd", None))
        break
    except Exception as e:
        print("FAIL", i, type(e).__name__, str(e)[:300])
