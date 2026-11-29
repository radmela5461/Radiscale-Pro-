import json,os
from pathlib import Path
PATH=Path(os.getenv("LOCALAPPDATA",str(Path.home())))/"RadiscalePro"/"settings.json"
def load():
    try:
        d=json.loads(PATH.read_text(encoding="utf-8"))
        return d if isinstance(d,dict) else {}
    except (OSError,ValueError):return {}
def save(d):
    try:
        PATH.parent.mkdir(parents=True,exist_ok=True)
        temp=PATH.with_suffix(".tmp")
        temp.write_text(json.dumps(d,ensure_ascii=False),encoding="utf-8")
        temp.replace(PATH)
    except OSError:pass
