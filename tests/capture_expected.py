"""기대값 기록기 — 2022년 원본(태그 legacy-start, .venv)이 실제로 낸 출력을 tests/expected/ 에 쓴다.

한 번만 쓰는 도구다. 기대값은 사람이 커밋한 뒤로 고치지 않는다(CLAUDE.md 「폴더」).
원본이 아니면(앱 코드가 legacy-start 와 다르거나 판이 다르면) 아무것도 쓰지 않고 멈춘다.

    .\.venv\Scripts\python.exe tests\capture_expected.py
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bakerydemo.settings.dev")

ORIGINAL = {"python": "3.10", "django": "4.0.10", "wagtail": "2.16.3", "tag": "legacy-start"}


def main():
    import django

    django.setup()
    import wagtail

    versions = {"python": "%d.%d" % sys.version_info[:2], "django": django.get_version(),
                "wagtail": wagtail.__version__}
    for key in ("python", "django", "wagtail"):
        if versions[key] != ORIGINAL[key]:
            sys.exit(f"멈춤: 원본 판이 아니다 — {key} {versions[key]} (원본 {ORIGINAL[key]})")
    changed = subprocess.run(["git", "diff", "--quiet", ORIGINAL["tag"], "--", "bakerydemo", "manage.py",
                              "requirements", "requirements.txt"]).returncode
    if changed:
        sys.exit(f"멈춤: 앱 코드가 {ORIGINAL['tag']} 와 다르다(git diff {ORIGINAL['tag']} -- bakerydemo)")
    commit = subprocess.run(["git", "rev-parse", "--short", ORIGINAL["tag"] + "^{commit}"], capture_output=True,
                            text=True).stdout.strip()

    from django.test.runner import DiscoverRunner

    import tests.support as support

    support.RECORDING = {}
    failures = DiscoverRunner(verbosity=1, interactive=False).run_tests(["tests"])
    if failures:
        sys.exit(f"멈춤: 기록 중 테스트 {failures}개가 실패했다. 기대값을 쓰지 않는다.")
    if "--dry-run" in sys.argv:
        for section, values in sorted(support.RECORDING.items()):
            print(f"(쓰지 않음) {section}: {len(values)}개")
        return

    support.EXPECTED_DIR.mkdir(exist_ok=True)
    meta = {"source": f"{ORIGINAL['tag']} ({commit}) + .venv", **versions,
            "fixed_time": support.FIXED_NOW.isoformat(), "data": "load_initial_data (bakerydemo.json)"}
    for section, values in sorted(support.RECORDING.items()):
        path = support.EXPECTED_DIR / f"{section}.json"
        payload = {"_meta": meta, **dict(sorted(values.items()))}
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"기록: {path.relative_to(ROOT)} ({len(values)}개)")


if __name__ == "__main__":
    main()
