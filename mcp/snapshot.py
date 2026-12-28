"""Fetch public data only. Never extract or execute repository scripts."""
import io, json, re, tempfile, urllib.request, zipfile
from pathlib import Path

REPO = "syafrieyunizar/slide-stop-slop"
CACHE = Path(__file__).parent / ".cache"
SECTIONS = dict(main="SKILL.md", **{
    k: f"references/{v}.md" for k, v in zip(
        "medical general storyline anti_slop humanizer citation custom_template".split(),
        "archetypes-medis archetypes-umum storyline-format anti-slop-rules humanizer-id citation-vancouver template-baru".split(), strict=True)})
SCRIPTS = ["scripts/"+s+".py" for s in
           "build_deck validate_deck render_preview inventory_template match_template".split()]

def fetch(url, limit):
    with urllib.request.urlopen(url, timeout=60) as r:
        body = r.read(limit+1)
    if len(body)>limit:
        raise ValueError("Data terlalu besar")
    return body

def preview(code, n):
    return f"docs/assets/{code.lower()}/{n}.png"

def require(ok):
    if not ok:
        raise ValueError("Snapshot GitHub tidak valid")

def validate(read):
    cat = json.loads(read("catalog/catalog.json"))
    require(cat["schema"]=="slidestopslop.catalog/1" and cat["templates"])
    codes = set()
    for item in cat["templates"]:
        c = item["code"]
        require(re.fullmatch("[A-Z0-9-]{1,32}", c) and c not in codes)
        codes.add(c)
        require(item["manifest"]==f"manifests/{c}.json" and item["name"] and item["category"] in cat["categories"])
        m = json.loads(read("catalog/"+item["manifest"]))
        require(m["code"]==c and m["schema"]=="slidestopslop.manifest/1" and m["slides"])
        indices = {s["index"] for s in m["slides"]}
        if item.get("template_file"):
            require(item["template_file"]==f"themes/{c}.pptx")
        for n in item.get("previews",{}):
            require(n.isdecimal() and int(n) in indices and read(preview(c,n)).startswith(b"\x89PNG\r\n\x1a\n"))
    for p in SECTIONS.values():
        require(read(p).decode().strip())
    return cat

def sync():
    sha = json.loads(fetch(f"https://api.github.com/repos/{REPO}/commits/main", 8_000_000))["sha"]
    require(re.fullmatch("[0-9a-f]{40}",sha))
    CACHE.mkdir(exist_ok=True)
    target = CACHE / sha
    if not target.exists():
        import concurrent.futures, hashlib
        tree=json.loads(fetch(f"https://api.github.com/repos/{REPO}/git/trees/{sha}?recursive=1",4000000))
        require(not tree["truncated"])
        blobs={x["path"]:x for x in tree["tree"] if x["type"]=="blob"}
        with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
            root=Path(tmp)/"data"
            def copy(p):
                b=fetch(f"https://raw.githubusercontent.com/{REPO}/{sha}/{p}",4000000)
                require(hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()==blobs[p]["sha"])
                dest=root/p
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(b)
            paths=[p for p in blobs if p in SECTIONS.values() or p=="catalog/catalog.json" or re.fullmatch(r"catalog/manifests/[A-Z0-9-]+\.json|docs/assets/[a-z0-9-]+/[0-9]+\.png",p)]
            require(len(paths)<500 and sum(blobs[p]["size"] for p in paths)<50000000)
            with concurrent.futures.ThreadPoolExecutor(6) as pool:
                list(pool.map(copy,paths))
            cat=validate(lambda p:(root/p).read_bytes())
            for p in SCRIPTS+[t["template_file"] for t in cat["templates"] if t.get("template_file")]:
                require(blobs[p]["size"]>0)

            scripts_tree = next(x["sha"] for x in tree["tree"] if x["path"]=="scripts" and x["type"]=="tree")
            (root/"scripts.tree").write_text(scripts_tree)
            root.rename(target)
    else:
        validate(lambda p:(target/p).read_bytes())
    temp = CACHE/"latest.tmp"
    temp.write_text(sha)
    temp.replace(CACHE/"latest")
    return sha

if __name__=="__main__":
    print(sync())

