"""제안요청서(RFP)에서 본문 텍스트를 뽑는다.

    python3 scripts/rfp_text.py <제안요청서.hwpx|.pdf|.txt|.md> [--out work/<작업>/rfp.txt]

hwpx 는 표준 라이브러리만으로 읽는다(zip 안의 Contents/section*.xml).
pdf 는 poppler 의 pdftotext 가 있어야 한다. 옛 .hwp(바이너리)는 한글에서 hwpx 나 pdf 로 저장해 넣는다.
"""
import argparse
import re
import shutil
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

SECTION = re.compile(r"Contents/section(\d+)\.xml$")


def local(tag):
    return tag.rsplit("}", 1)[-1]


def paragraph_text(p):
    """문단 하나의 글자만. 표 안 문단은 따로 돌기 때문에 여기서 줍지 않는다."""
    parts = []
    for run in p:
        if local(run.tag) != "run":
            continue
        for t in run:
            if local(t.tag) == "t":
                parts.append("".join(t.itertext()))
    return "".join(parts).strip()


def hwpx_text(path):
    with zipfile.ZipFile(path) as z:
        sections = sorted((n for n in z.namelist() if SECTION.search(n)), key=lambda n: int(SECTION.search(n).group(1)))
        if not sections:
            sys.exit(f"{path}: hwpx 안에 Contents/section*.xml 이 없습니다")
        cover = z.read("Preview/PrvText.txt").decode("utf-8", "replace") if "Preview/PrvText.txt" in z.namelist() else ""
        lines = []
        for name in sections:
            root = ET.fromstring(z.read(name))
            lines += [t for p in root.iter() if local(p.tag) == "p" and (t := paragraph_text(p))]
    head = f"=== 첫 쪽 미리보기 ===\n{cover.strip()}\n\n" if cover.strip() else ""
    return head + "=== 본문 ===\n" + "\n".join(lines)


def pdf_text(path):
    if not shutil.which("pdftotext"):
        sys.exit("pdf 를 읽으려면 pdftotext 가 필요합니다 (macOS: brew install poppler)")
    return subprocess.run(["pdftotext", "-layout", str(path), "-"], check=True, capture_output=True, text=True).stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rfp", type=Path)
    ap.add_argument("--out", type=Path, help="텍스트를 저장할 경로 (없으면 화면에 출력)")
    a = ap.parse_args()
    if not a.rfp.exists():
        sys.exit(f"파일이 없습니다: {a.rfp}")
    ext = a.rfp.suffix.lower()
    if ext == ".hwpx":
        text = hwpx_text(a.rfp)
    elif ext == ".pdf":
        text = pdf_text(a.rfp)
    elif ext in (".txt", ".md"):
        text = a.rfp.read_text(encoding="utf-8")
    elif ext == ".hwp":
        sys.exit(".hwp 는 읽지 못합니다. 한글에서 [다른 이름으로 저장] → hwpx 또는 pdf 로 저장해 주세요")
    else:
        sys.exit(f"지원하지 않는 형식입니다: {ext} (hwpx, pdf, txt, md)")
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(text, encoding="utf-8")
        print(f"rfp: {a.out} ({len(text):,}자)")
    else:
        print(text)


if __name__ == "__main__":
    main()
