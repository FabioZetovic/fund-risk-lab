import json
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen

URL = "https://birajfond.com/api/funds"

request = Request(URL, headers={"User-Agent": "fund-risk-lab/0.1 (learning project)"})
with urlopen(request) as response:
    data = json.load(response)

out = Path("data/raw") / f"funds_{date.today()}.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(data), encoding="utf-8")

print(type(data).__name__, len(data))
if isinstance(data, dict):
    print(list(data.keys()))
else:
    print(list(data[0].keys()))