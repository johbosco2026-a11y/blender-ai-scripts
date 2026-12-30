import re
from pathlib import Path
from xai_sdk import Client

KEYFILE = Path(r"C:\Users\Admin\Desktop\keys2.txt")
keys = re.findall(r"AQ\.[\w-]+", KEYFILE.read_text())
for i, key in enumerate(keys):
    try:
        client = Client(api_key=key)
        names = [m.name for m in client.models.list()]
        video = [n for n in names if "video" in n.lower() or "image" in n.lower()]
        print("XAIKEY %d OK models=%s" % (i, ", ".join(video[:15])))
    except Exception as e:
        print("XAIKEY %d FAIL %s" % (i, type(e).__name__))
