"""brief.json 의 방향(direction) 하나에 맞는 요소 이미지를 GPT 로 뽑는다.

    python3 scripts/gen_element.py work/<작업>/brief.json --id A                    # Codex 로 생성
    python3 scripts/gen_element.py work/<작업>/brief.json --id B --backend manual   # 프롬프트만 출력

프롬프트는 direction.element 에서 온다.
  {"preset": "3d-illustration", "fields": {...}, "size": "1536x1024"}  — prompts/<preset>.txt 의 {칸}을 채운다
  {"prompt": "자유 프롬프트", "size": "1024x1536"}                       — 그대로 쓴다
codex 백엔드는 Codex CLI(ChatGPT 로그인)의 이미지 생성 기능을 쓴다. 생성된 그림은
$CODEX_HOME/generated_images/<thread>/ 에 저장되고, 이 스크립트가 work/<작업>/elements/<id>-<n>.png 로 복사한다.
manual 백엔드는 ChatGPT 에 붙여 넣을 프롬프트와 저장할 경로만 알려 준다.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROMPTS = ROOT / "prompts"
DEFAULT_SIZE = "1536x1024"
SIZES = ("1024x1024", "1536x1024", "1024x1536")
CODEX_TIMEOUT_S = 600


def find_direction(brief, id_):
    for d in brief.get("directions", []):
        if d.get("id") == id_:
            return d
    sys.exit(f"brief.json 에 id 가 {id_} 인 direction 이 없습니다")


def build_prompt(element):
    if element.get("prompt"):
        return element["prompt"].strip()
    preset = PROMPTS / f"{element.get('preset', '')}.txt"
    if not preset.is_file():
        known = ", ".join(sorted(p.stem for p in PROMPTS.glob("*.txt")))
        sys.exit(f"element 에 prompt 나 preset 이 필요합니다 (preset: {known})")
    fields = {k: (", ".join(v) if isinstance(v, list) else v) for k, v in element.get("fields", {}).items()}
    try:
        return preset.read_text(encoding="utf-8").strip().format_map(fields)
    except KeyError as e:
        sys.exit(f"preset {preset.stem} 의 {e} 칸이 element.fields 에 없습니다")


def next_path(elements, id_):
    elements.mkdir(parents=True, exist_ok=True)
    names = (re.fullmatch(rf"{re.escape(id_)}-(\d+)\.png", p.name) for p in elements.iterdir())
    last = max((int(m.group(1)) for m in names if m), default=0)
    return elements / f"{id_}-{last + 1}.png"


def codex_generate(prompt, size, dest):
    if not shutil.which("codex"):
        sys.exit("codex CLI 가 없습니다. npm i -g @openai/codex 후 codex login 을 하거나 --backend manual 을 쓰세요")
    ask = (f"Use your image generation tool to create exactly one image at {size}. "
           f"Do not write or edit any files. Image prompt:\n\n{prompt}")
    cmd = ["codex", "exec", "--skip-git-repo-check", "--json", "-s", "read-only", ask]
    started = time.time()
    try:
        run = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=CODEX_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        sys.exit(f"codex 가 {CODEX_TIMEOUT_S}초 안에 끝나지 않았습니다. 잠시 뒤 다시 하거나 --backend manual 을 쓰세요")
    thread = None
    for line in run.stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "thread.started":
            thread = event.get("thread_id")
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    images = sorted((home / "generated_images" / str(thread)).glob("*.png"), key=lambda p: p.stat().st_mtime)
    if run.returncode != 0 or not images:
        tail = (run.stderr or run.stdout).strip().splitlines()[-8:]
        sys.exit("codex 가 이미지를 만들지 못했습니다 (로그인·사용량 한도 확인):\n  " + "\n  ".join(tail))
    shutil.copy2(images[-1], dest)
    print(f"element: {dest} ({time.time() - started:.0f}초, codex thread {thread})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("brief", type=Path)
    ap.add_argument("--id", required=True, help="brief.json directions[].id")
    ap.add_argument("--backend", choices=["codex", "manual"], default="codex")
    a = ap.parse_args()
    brief = json.loads(a.brief.read_text(encoding="utf-8"))
    element = find_direction(brief, a.id).get("element", {})
    if element.get("file"):
        sys.exit(f"{a.id} 는 element.file 로 이미 이미지를 지정했습니다. 새로 뽑으려면 file 을 지우세요")
    prompt = build_prompt(element)
    size = element.get("size", DEFAULT_SIZE)
    if size not in SIZES:
        sys.exit(f"size 는 {', '.join(SIZES)} 중 하나여야 합니다 (지금: {size})")
    dest = next_path(a.brief.parent / "elements", a.id)
    if a.backend == "manual":
        print(f"아래 프롬프트를 ChatGPT 에 넣고 {size} 로 생성한 뒤 PNG 를 저장하세요:\n  {dest}\n")
        print(prompt)
        return
    codex_generate(prompt, size, dest)


if __name__ == "__main__":
    main()
