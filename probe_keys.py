import re
from pathlib import Path
from google import genai

KEYFILE = Path(r"C:\Users\Admin\Desktop\keys2.txt")
keys = [line.strip() for line in KEYFILE.read_text().splitlines() if line.strip().startswith("AIza")]
for i, key in enumerate(keys):
    try:
        client = genai.Client(api_key=key)
        names = [m.name for m in client.models.list()]
        interesting = [n for n in names if "image" in n.lower() or "3.1" in n or "lite" in n.lower()]
        print("KEY %d OK count=%d models=%s" % (i, len(names), ", ".join(interesting[:20])))
    except Exception as e:
        print("KEY %d FAIL %s" % (i, type(e).__name__))
