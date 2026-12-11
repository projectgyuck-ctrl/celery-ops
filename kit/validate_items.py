"""items/ 폴더의 모든 아이템 양식을 수록 규칙으로 검사한다. 하나라도 어기면 종료 코드 1 (GitHub 자동 검사용).
사용법: python kit/validate_items.py items"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from celery_kit import validate

def check_folder(folder):
    folder = pathlib.Path(folder); res = {}
    for f in sorted(folder.rglob("*.json")):
        if f.name == "template.json":
            continue
        key = f.relative_to(folder).as_posix()
        try:
            res[key] = validate(json.loads(f.read_text(encoding="utf-8")))
        except json.JSONDecodeError as e:
            res[key] = [f"JSON 형식 오류: {e}"]
    return res

if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "items"
    res = check_folder(folder) if pathlib.Path(folder).exists() else {}
    bad = {k: v for k, v in res.items() if v}
    for k, v in res.items():
        print(("통과  " if not v else "차단  ") + k + ("" if not v else "\n      - " + "\n      - ".join(v)))
    print(f"\n{len(res)}개 중 통과 {len(res) - len(bad)}개, 차단 {len(bad)}개")
    sys.exit(1 if bad else 0)
