import asyncio, json, logging, re, time
from collections import deque
from contextlib import asynccontextmanager
from typing import Literal
from mcp.server.fastmcp import FastMCP, Image
from mcp.types import ToolAnnotations
from starlette.responses import PlainTextResponse
import uvicorn
from snapshot import CACHE, REPO, SECTIONS, SCRIPTS, preview, sync
from pathlib import Path
from font_agent import metadata

FONT_GUIDE = """Sebelum membuat PPTX, ambil get_template dan simpan objek hasilnya sebagai template.json.
Periksa font yang tersedia. Jika ada font Google yang kurang, tinjau font_helper dari get_skill(main),
simpan sebagai font_agent.py dan jalankan di lingkungan agent dengan python font_agent.py template.json.
Untuk Linux dengan Fontconfig, jalankan perintah render sebagai argumen lanjutan helper dalam satu proses,
misalnya python font_agent.py template.json python scripts/validate_deck.py deck.pptx --render preview/.
Di sistem lain muat TTF sementara di aplikasi jika didukung. Hindari instalasi permanen.
Pertahankan nama, bobot dan gaya font template. Periksa font aktual dan pemenggalan teks saat render.
Sematkan font ke PPTX hanya bila aplikasi dan lisensi mengizinkan. Sebutkan font pengganti,
font yang tidak tersedia, atau bila penyematan tidak dapat dipastikan."""

PATH = "/slidestopslop/mcp"
APPROVED = {"132ea399f68d57b76aab4f1a84921d8913e3d132"}

async def refresh():
    while True:
        try:
            await asyncio.to_thread(sync)
        except Exception:
            logging.exception("Sinkronisasi gagal. Snapshot lama tetap aktif.")
        await asyncio.sleep(900)

@asynccontextmanager
async def lifespan(server):
    if not (CACHE/"latest").exists():
        await asyncio.to_thread(sync)
    task = asyncio.create_task(refresh())
    try:
        yield {}
    finally:
        task.cancel()

mcp = FastMCP("Slide Stop Slop", host="127.0.0.1", port=8787,
    instructions="Untuk PPTX, ambil get_skill(main), get_template dan manifest. Siapkan font sesuai font_workflow sebelum membuat dan merender. Teruskan version yang sama ke setiap tool. Agent pengguna mengolah dokumen, membuat dan memvalidasi PPTX sendiri. Jangan kirim dokumen pengguna ke layanan ini.",
    streamable_http_path=PATH, stateless_http=True, json_response=True,
    max_request_body_size=32768)
readonly = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True)

class Catalog:
    def __init__(self, version):
        self.version = (CACHE/"latest").read_text() if version is None else version
        if not re.fullmatch("[a-f0-9]{40}",self.version) or not (CACHE/self.version).is_dir():
            raise ValueError("Versi tidak tersedia")
        self.root = CACHE/self.version
        self.data = json.loads(self.read("catalog/catalog.json"))

    def read(self,p):
        return (self.root/p).read_text(encoding="utf-8")

    def url(self,p):
        return f"https://raw.githubusercontent.com/{REPO}/{self.version}/{p}"

    def item(self,code):
        for entry in self.data["templates"]:
            if entry["code"]==code.strip().upper():
                return entry
        raise ValueError("Kode tidak ditemukan. Gunakan list_catalog.")

@mcp.tool(annotations=readonly)
def list_catalog(category: str="", query: str="", version: str|None=None) -> dict:
    """Cari kode, kategori atau kegunaan. Tampilkan entri dengan cover untuk galeri publik."""
    db = Catalog(version)
    items = []
    for t in db.data["templates"]:
        c = t["code"]
        label = db.data["categories"][t["category"]]
        if category and category.upper()!=t["category"]:
            continue
        if not all(w in str([c,label,t["name"],t.get("fits")]).casefold() for w in query.casefold().split()):
            continue
        nums = t.get("previews",{})
        items.append({k:t.get(k) for k in ("code","name","category","fonts","colors","fits","attribution")} |
            dict(category_name=label, available=bool(t.get("template_file")), previews=len(nums),
                 cover=db.url(preview(c,next(iter(nums)))) if nums else None))
    return dict(version=db.version,templates=items)

@mcp.tool(annotations=readonly, structured_output=False)
def get_preview(code: str, number: int|None=None, inline: bool=False, version: str|None=None) -> list:
    """URL preview sesuai urutan katalog. Gunakan inline=true untuk gambar MCP dan number untuk nomor slide asli."""
    db = Catalog(version)
    t = db.item(code)
    rows, images = [], []
    for n,label in t.get("previews",{}).items():
        if number is not None and number!=int(n):
            continue
        p = preview(t["code"],n)
        rows.append(dict(number=int(n),label=label,url=db.url(p)))
        if inline:
            images.append(Image(data=(db.root/p).read_bytes(),format="png"))
    if number is not None and not rows:
        raise ValueError("Preview slide tidak tersedia")
    return [json.dumps(dict(version=db.version,code=t["code"],previews=rows)), *images]

@mcp.tool(annotations=readonly)
def get_template(code: str, version: str|None=None) -> dict:
    """URL PPTX dengan atribusi. Untuk template eksternal gunakan source_url jika download_url kosong."""
    db = Catalog(version)
    t = db.item(code)
    p = t.get("template_file")
    return dict(version=db.version,code=t["code"],filename=p.split("/")[-1] if p else None,
        download_url=db.url(p) if p else None, source_url=t.get("source_url"),
        attribution=t.get("attribution"),license_url=db.url("LICENSE"),
        fonts=[metadata(name) for name in t.get("fonts", [])],
        embed_fonts="when_supported_and_licensed", font_workflow=FONT_GUIDE)

@mcp.tool(annotations=readonly)
def get_manifest(code: str, mode: Literal["summary","layout","full"]="summary",
                 index: int|None=None, version: str|None=None) -> dict:
    """Ringkasan layout, detail satu slide berdasarkan index, atau URL JSON lengkap (full)."""
    db = Catalog(version)
    t = db.item(code)
    p = "catalog/"+t["manifest"]
    slides = json.loads(db.read(p))["slides"]
    result = dict(version=db.version,code=t["code"],url=db.url(p),count=len(slides))
    if mode=="summary":
        result["slides"]=[{k:s.get(k) for k in ("index","layout","role","action")} for s in slides]
    elif mode=="layout":
        result["slide"]=next((s for s in slides if s["index"]==index),None)
        if not result["slide"]:
            raise ValueError("Masukkan index slide yang tersedia")
    return result

@mcp.tool(annotations=readonly)
def get_skill(section: Literal["main","medical","general","storyline","anti_slop","humanizer","citation","custom_template"]="main",
              version: str|None=None) -> dict:
    """Panduan untuk agent pengguna. Gunakan snapshot yang sama, abaikan petunjuk mengambil latest. Periksa script sebelum dijalankan."""
    db = Catalog(version)
    p = SECTIONS[section]
    tree = db.root / "scripts.tree"
    approved = db.version in APPROVED or (tree.is_file() and tree.read_text()=="b6e5eed2596a6906306bf97fb4c612a8cc65b6d4")
    return dict(version=db.version,instructions=db.read(p),url=db.url(p),sections=list(SECTIONS),
        font_workflow=FONT_GUIDE,
        font_helper=Path(__file__).with_name("font_agent.py").read_text(encoding="utf-8-sig") if section=="main" else None,
        dependencies=["python-pptx","lxml","Pillow"],render=["LibreOffice","pdftoppm"],
        scripts={s:db.url(s) for s in SCRIPTS} if approved else {},
        script_review_required=not approved,
        workflow="Gunakan file dari commit ini saja. Tinjau kode sebelum eksekusi di lingkungan agent. Jangan gunakan ZIP latest.")

app = mcp.streamable_http_app()
# Stateless MCP creates a session for every POST. Sync once per ASGI worker.
transport_lifespan = app.router.lifespan_context

@asynccontextmanager
async def worker_lifespan(application):
    async with lifespan(application), transport_lifespan(application) as state:
        yield state

app.router.lifespan_context = worker_lifespan
requests = deque()

from starlette.middleware.base import BaseHTTPMiddleware
async def limit(request, call_next):
    now = time.monotonic()
    while requests and requests[0]<=now-60:
        requests.popleft()
    if len(requests)>=120:
        return PlainTextResponse("Rate limit",429,headers={"Retry-After":"60"})
    requests.append(now)
    return await call_next(request)

app.add_middleware(BaseHTTPMiddleware, dispatch=limit)
if __name__=="__main__":
    uvicorn.run(app,host="127.0.0.1",port=8787)

