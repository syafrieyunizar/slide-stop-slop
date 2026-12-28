"""Prepare template fonts on the agent's machine, never on the MCP host."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.parse import quote
from urllib.request import urlopen
from xml.sax.saxutils import escape

FAMILIES = {
    "Archivo", "Archivo Black", "Manrope", "Nunito", "Poppins", "Montserrat",
    "Inter", "Encode Sans Semi Expanded", "Noto Sans Thai", "Ubuntu",
    "Exo", "Palanquin Dark", "Rubik",
}
WEIGHTS = {" ExtraBold": 800, " SemiBold": 600, " Medium": 500}


def metadata(name):
    family, weight = name, None
    for suffix, value in WEIGHTS.items():
        if name.endswith(suffix):
            family, weight = name.removesuffix(suffix), value
            break
    google = family in FAMILIES
    return dict(name=name, family=family, weight=weight, required=True,
                source="Google Fonts" if google else "local",
                url="https://fonts.google.com/specimen/" + quote(family, safe="").replace("%20", "+") if google else None)


def fetch(url):
    with urlopen(url, timeout=30) as response:
        data = response.read(16_000_001)
    if len(data) > 16_000_000:
        raise ValueError("Font terlalu besar")
    return data


def download(family, folder):
    slug = family.lower().replace(" ", "")
    for license_dir in ("ofl", "ufl", "apache"):
        path = f"{license_dir}/{slug}"
        try:
            entries = json.loads(fetch("https://api.github.com/repos/google/fonts/contents/" + path))
        except Exception as exc:
            if getattr(exc, "code", None) == 404:
                continue
            raise
        count = 0
        for obj in entries:
            name = obj["name"]
            if not name.startswith(tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")) or any(x in name for x in "/\\:"):
                continue
            if not (name.endswith(".ttf") or name in {"OFL.txt", "UFL.txt", "LICENSE.txt"}):
                continue
            data = fetch(f"https://raw.githubusercontent.com/google/fonts/main/{path}/{quote(name)}")
            if name.endswith(".ttf"):
                if data[:4] not in (b"\x00\x01\x00", b"OTTO"):
                    raise ValueError("Format font tidak sesuai")
                count += 1
            (folder / (slug + "-" + name)).write_bytes(data)
        if count:
            return
    raise ValueError("Tidak ada TTF untuk keluarga font ini")


def prepare(template):
    folder = Path(tempfile.mkdtemp(prefix="med-fonts-"))
    for family in sorted({f["family"] for f in template["fonts"]}):
        if family not in FAMILIES:
            print("Periksa font sistem:", family, file=sys.stderr)
            continue
        try:
            download(family, folder)
        except (ValueError, OSError, KeyError) as exc:
            print("Periksa font pengganti:", family, exc, file=sys.stderr)
    print("Folder font sementara:", folder, file=sys.stderr)
    if sys.platform.startswith("linux") and Path("/etc/fonts/fonts.conf").exists():
        conf = folder / "fonts.conf"
        conf.write_text('<fontconfig><include>/etc/fonts/fonts.conf</include><dir>'
                        + escape(str(folder)) + '</dir></fontconfig>', encoding="utf-8")
        os.environ["FONTCONFIG_FILE"] = str(conf)
    else:
        print("Muat font dari folder ini di aplikasi render jika didukung.", file=sys.stderr)
    return folder


if __name__ == "__main__":
    prepare(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig")))
    if len(sys.argv) > 2:
        sys.exit(subprocess.call(sys.argv[2:]))

