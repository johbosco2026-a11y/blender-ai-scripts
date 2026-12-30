import re
from pathlib import Path
import requests

KEYFILE = Path(r"C:\Users\Admin\Desktop\keys.txt")
text = KEYFILE.read_text()
or_key = re.search(r"sk-or-v1-[\w]+", text).group(0)
r = requests.get("https://openrouter.ai/api/v1/models",
                 headers={"Authorization": "Bearer " + or_key}, timeout=60)
print("STATUS", r.status_code)
if r.ok:
    models = r.json().get("data", [])
    print("COUNT", len(models))
    for m in models:
        mid = m.get("id", "")
        if any(k in mid.lower() for k in ("image", "video", "gemini", "flux", "seedream")):
            print("MODEL", mid)
else:
    print("ERROR", r.text[:300])
