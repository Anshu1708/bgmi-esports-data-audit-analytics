import json
import os
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path
import jsonschema

PBI_BASE = Path(__file__).resolve().parent.parent / "powerbi"
APP_PBIP = PBI_BASE / "BGMI_Esports_App_Dashboard.pbip"
APP_REP = PBI_BASE / "BGMI_Esports_App_Dashboard.Report"
SDIR = Path(os.environ.get("PBI_SCHEMA_DIR", str(Path(tempfile.gettempdir()) / "pbi_schemas_cache")))
SDIR.mkdir(parents=True, exist_ok=True)

ROOT_SCHEMAS = [
    "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
    "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
    "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
    "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.1.0/schema.json",
    "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
    "https://raw.githubusercontent.com/microsoft/powerbi-desktop-samples/main/Report%20Theme%20JSON%20Schema/reportThemeSchema-2.151.json",
    "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmarksMetadata/1.0.0/schema.json",
    "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmark/2.1.0/schema.json",
    "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
    "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.7.0/schema.json",
]

store = {}
for sf in SDIR.glob("*.json"):
    obj = json.loads(sf.read_text(encoding="utf-8"))
    sid = obj.get("$id") or obj.get("id")
    if sf.name == "reportTheme_2_151.json":
        sid = "https://raw.githubusercontent.com/microsoft/powerbi-desktop-samples/main/Report%20Theme%20JSON%20Schema/reportThemeSchema-2.151.json"
    if sid:
        store[sid] = obj


def fetch_missing(url: str):
    if url in store:
        return store[url]
    print("  Fetching schema:", url)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        obj = json.loads(r.read().decode("utf-8"))
        store[url] = obj
        return obj


for root_url in ROOT_SCHEMAS:
    fetch_missing(root_url)

changed = True
while changed:
    changed = False
    for sid, obj in list(store.items()):
        stack = [obj]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                if "$ref" in cur and not cur["$ref"].startswith("#"):
                    abs_url = urllib.parse.urljoin(sid, cur["$ref"].split("#")[0])
                    if abs_url not in store:
                        fetch_missing(abs_url)
                        changed = True
                stack.extend(cur.values())
            elif isinstance(cur, list):
                stack.extend(cur)

print(f"Loaded {len(store)} strict schemas into resolver.")

failures = []


def check(fpath: Path, schema_url: str):
    from referencing import Registry, Resource
    import referencing.jsonschema

    inst = json.loads(fpath.read_text(encoding="utf-8"))
    reg = Registry()
    for sid, sobj in store.items():
        reg = reg.with_resource(sid, Resource.from_contents(sobj, default_specification=referencing.jsonschema.DRAFT7))
    v = jsonschema.Draft7Validator(store[schema_url], registry=reg)
    try:
        v.validate(inst)
    except Exception as e:
        failures.append((str(fpath.relative_to(PBI_BASE)), str(e).splitlines()[0]))


check(APP_PBIP, ROOT_SCHEMAS[0])
check(APP_REP / "definition.pbir", ROOT_SCHEMAS[1])
check(APP_REP / "definition" / "version.json", ROOT_SCHEMAS[2])
check(APP_REP / "definition" / "report.json", ROOT_SCHEMAS[3])
check(APP_REP / "definition" / "pages" / "pages.json", ROOT_SCHEMAS[4])
check(APP_REP / "StaticResources" / "RegisteredResources" / "BGMI_Esports_AppTheme.json", ROOT_SCHEMAS[5])
check(APP_REP / "definition" / "bookmarks" / "bookmarks.json", ROOT_SCHEMAS[6])

for bm in (APP_REP / "definition" / "bookmarks").glob("*.bookmark.json"):
    check(bm, ROOT_SCHEMAS[7])
for pg in (APP_REP / "definition" / "pages").glob("*/page.json"):
    check(pg, ROOT_SCHEMAS[8])
for vs in (APP_REP / "definition" / "pages").glob("*/visuals/*/visual.json"):
    check(vs, ROOT_SCHEMAS[9])

if failures:
    print(f"FAILED ({len(failures)} errors):")
    for fp, err in failures[:20]:
        print(f"  {fp}: {err}")
    raise SystemExit(1)
else:
    print("100% STRICT DRAFT-07 VALIDATION PASSED ZERO ERRORS ACROSS ALL FILES!")
