import json
from pathlib import Path

path = sorted(Path("data/raw").glob("funds_*.json"))[-1]
data = json.loads(path.read_text(encoding="utf-8"))

print("asOf:", data["asOf"])
print("banks:", str(data["banks"])[:200])

funds = data["funds"]
print("number of funds:", len(funds))

first = funds[0]
for key, value in first.items():
    print(key, "->", type(value).__name__, "|", str(value)[:80])