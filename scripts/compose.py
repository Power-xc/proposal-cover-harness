"""brief.json 의 방향(directions)마다 표지 PNG 두 장을 만든다 (A4 가로 3508×2480, 300dpi).

    python3 scripts/compose.py work/<작업>/brief.json [--only A]

한 방향마다 두 장이 나온다.
  NN_<id>_배경(글없음).png  — PPT 에 깔고 글을 직접 얹는 용도
  NN_<id>_글배치_예시.png   — 발주기관·사업명·콘셉트·일정을 얹어 본 예시
레이아웃은 layouts/<이름>.html 이거나 작업 폴더 안의 직접 만든 HTML 이다 (layouts/README.md 의 약속을 따른다).
렌더링은 Chrome/Chromium 헤드리스로 한다. 경로가 다르면 CHROME 환경변수로 지정한다.
"""
import argparse
import base64
import html
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent.parent
LAYOUTS = ROOT / "layouts"
CANVAS = (1754, 1240)  # CSS px. 2배로 찍어 3508×2480
SCALE = 2
OUT_PX = (CANVAS[0] * SCALE, CANVAS[1] * SCALE)
DPI = 300
RENDER_BUDGET_MS = 8000  # 글꼴·이미지 로딩과 배치 스크립트를 기다리는 가상 시간
CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
]
REQUIRED = ("client", "title", "concept", "event", "date", "directions")
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".svg": "image/svg+xml"}


def find_chrome():
    for c in [os.environ.get("CHROME")] + CHROME_CANDIDATES:
        if c and (Path(c).exists() or shutil.which(c)):
            return shutil.which(c) or c
    sys.exit("Chrome/Chromium 을 찾지 못했습니다. 설치하거나 CHROME=/경로/chrome 로 지정하세요")


def data_uri(path):
    mime = MIME.get(path.suffix.lower())
    if not mime:
        sys.exit(f"이미지 형식을 모릅니다: {path} ({', '.join(MIME)})")
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        sys.exit(f"PNG 가 아닙니다: {path}")
    return struct.unpack(">II", head[16:24])


def set_png_dpi(path, dpi=DPI):
    """pHYs 청크를 넣어 PPT·한글이 A4 크기로 바로 앉히게 한다."""
    data = Path(path).read_bytes()
    chunks, pos = [], 8
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        if data[pos + 4:pos + 8] != b"pHYs":
            chunks.append(data[pos:pos + 12 + length])
        pos += 12 + length
    ppm = round(dpi / 0.0254)
    body = b"pHYs" + struct.pack(">IIB", ppm, ppm, 1)
    phys = struct.pack(">I", 9) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
    Path(path).write_bytes(data[:8] + chunks[0] + phys + b"".join(chunks[1:]))


def load_brief(path):
    brief = json.loads(path.read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED if not brief.get(k)]
    if missing:
        sys.exit(f"{path}: 빈 칸이 있습니다 — {', '.join(missing)}")
    ids = [d.get("id") for d in brief["directions"]]
    if not all(ids) or len(set(ids)) != len(ids):
        sys.exit(f"{path}: directions 마다 서로 다른 id 가 있어야 합니다 ({ids})")
    return brief


def resolve_layout(name, job):
    for cand in (job / name, LAYOUTS / f"{name}.html", LAYOUTS / name):
        if cand.is_file():
            return cand
    known = sorted(p.stem for p in LAYOUTS.glob("*.html"))
    sys.exit(f"레이아웃을 찾지 못했습니다: {name} (기본 제공: {', '.join(known)} 또는 작업 폴더 안 HTML 경로)")


def resolve_element(direction, job):
    given = direction.get("element", {}).get("file")
    if given:
        path = (job / given)
        if not path.is_file():
            sys.exit(f"element.file 이 없습니다: {path}")
        return path
    found = sorted((job / "elements").glob(f"{direction['id']}-*.*"), key=lambda p: p.stat().st_mtime)
    if not found:
        sys.exit(f"{direction['id']} 요소 이미지가 없습니다. 먼저 gen_element.py --id {direction['id']} 를 실행하세요")
    return found[-1]


def logo_slot(brief, key, label, job):
    path = brief.get(key)
    if not path:
        return html.escape(label), "empty"
    file = job / path
    if not file.is_file():
        sys.exit(f"{key} 파일이 없습니다: {file}")
    return f'<img src="{data_uri(file)}" alt="">', "logo"


def page_html(brief, direction, job, mode):
    title = brief["title"] if isinstance(brief["title"], list) else [brief["title"]]
    palette = "".join(f"{k}: {v}; " for k, v in direction.get("palette", {}).items() if k.startswith("--"))
    client_ci, client_cls = logo_slot(brief, "client_logo", "발주기관 CI", job)
    company_ci, company_cls = logo_slot(brief, "company_logo", "제안사 CI", job)
    shared = LAYOUTS / "_shared"
    values = {
        "common_css": (shared / "common.css").read_text(encoding="utf-8"),
        "fit_js": (shared / "fit.js").read_text(encoding="utf-8"),
        "palette_css": f"body {{ {palette}}}" if palette else "",
        "mode": mode,
        "element_uri": data_uri(resolve_element(direction, job)),
        "client": html.escape(brief["client"]),
        "title_html": "".join(f'<div class="line">{html.escape(t)}</div>' for t in title),
        "concept": html.escape(brief["concept"]),
        "event": html.escape(brief["event"]),
        "date": html.escape(brief["date"]),
        "client_ci": client_ci, "client_ci_class": client_cls,
        "company_ci": company_ci, "company_ci_class": company_cls,
    }
    layout = resolve_layout(direction.get("layout", "illustration"), job)
    return Template(layout.read_text(encoding="utf-8")).substitute(values)


def chrome(binary, url, profile, *extra):
    cmd = [binary, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
           "--no-default-browser-check", f"--user-data-dir={profile}", f"--force-device-scale-factor={SCALE}",
           f"--window-size={CANVAS[0]},{CANVAS[1]}", f"--virtual-time-budget={RENDER_BUDGET_MS}", *extra, url]
    run = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if run.returncode != 0:
        sys.exit(f"Chrome 렌더링 실패:\n{run.stderr[-800:]}")
    return run.stdout


def render(binary, page, out, check_fit):
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "page.html"
        src.write_text(page, encoding="utf-8")
        url = src.as_uri()
        fit = None
        if check_fit:
            dom = chrome(binary, url, Path(tmp) / "p1", "--dump-dom")
            m = re.search(r'data-fit="(\w+)"', dom)
            fit = m.group(1) if m else "unknown"
            px = re.search(r'data-title-px="([\d.]+)"', dom)
            fit += f" (제목 {px.group(1)}px)" if px else ""
        chrome(binary, url, Path(tmp) / "p2", f"--screenshot={out}")
    if png_size(out) != OUT_PX:
        sys.exit(f"{out.name}: 크기가 {png_size(out)} 입니다. {OUT_PX} 이어야 합니다")
    set_png_dpi(out)
    return fit


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("brief", type=Path)
    ap.add_argument("--only", help="이 id 의 방향만 다시 만든다")
    a = ap.parse_args()
    brief, job = load_brief(a.brief), a.brief.parent
    out_dir = job / "out"
    out_dir.mkdir(exist_ok=True)
    binary = find_chrome()
    failed = []
    for n, d in enumerate(brief["directions"]):
        if a.only and d["id"] != a.only:
            continue
        for k, (mode, label) in enumerate((("bg", "배경(글없음)"), ("full", "글배치_예시"))):
            out = out_dir / f"{n * 2 + k + 1:02d}_{d['id']}_{label}.png"
            fit = render(binary, page_html(brief, d, job, mode), out, check_fit=(mode == "full"))
            print(f"out: {out.relative_to(job)}  {OUT_PX[0]}x{OUT_PX[1]} {DPI}dpi" + (f"  글 맞춤 {fit}" if fit else ""))
            if fit and not fit.startswith("ok"):
                failed.append(out.name)
    if failed:
        sys.exit(f"글이 글 영역을 넘쳤습니다: {', '.join(failed)} — 제목을 두 줄로 나누거나 줄여 주세요")


if __name__ == "__main__":
    main()
