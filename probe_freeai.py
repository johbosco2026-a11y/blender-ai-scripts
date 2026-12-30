import json
import re
from pathlib import Path

import requests

KEY = re.search(r"sk-free-[\w]+", Path(r"C:\Users\Admin\Desktop\keys.txt").read_text()).group(0)
H = {"Authorization": "Bearer " + KEY}
for path in ("/v1/models", "/v1/providers", "/health"):
    try:
        r = requests.get("https://api.free.ai" + path, headers=H, timeout=60)
        print("PATH", path, "STATUS", r.status_code)
        if r.ok:
            data = r.json()
            text = json.dumps(data)
            print("SIZE", len(text))
            if path == "/v1/models":
                models = data.get("data", data if isinstance(data, list) else [])
                for m in models:
                    mid = str(m.get("id", m.get("name", "")))
                    if any(k in mid.lower() for k in ("sdxl", "flux", "image", "video", "kling", "wan", "seed")):
                        print("MODEL", mid)
            else:
                print("BODY", text[:400])
        else:
            print("BODY", r.text[:300])
    except Exception as e:
        print("PATH", path, "ERROR", type(e).__name__, str(e)[:120])
