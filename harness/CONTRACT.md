# bakerydemo 업그레이드 검증 기준 — 지킬 기능과 완료 기준

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능(회귀 테스트)과, 「올렸다」고 볼 조건의 목록이다.
- 요청: `notes/request.md` · 지킬 기능 체크리스트: `notes/keep.md` · 문제 기록: `notes/problems.md` (P1–P15) · 차이 분석: `notes/gap.md`
- 테스트가 「맞다」고 볼 값은 **2022년 원본이 실제로 낸 출력**이다(`tests/expected/`). 버그처럼 보이는 동작(`notes/keep.md`의 ⚠️ 11곳)도 원본 출력 그대로가 정답이다 — 2026-12-09에 모두 「유지」로 정했다.
- 기준 커밋: 태그 `legacy-start` (e6ce35a, 2022-04-11 원본 그대로).

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 유지할 기능 · 완료 기준 · 변경 범위 | 올리기 전(지금) | Claude 초안, 사람이 확인 |
| 유지할 기능 표의 「기대값」 · 「테스트」 칸 | 기능 중심 테스트 | 【미정 — 기대값 파일을 누가 만드는지 정해지지 않았다】 |
| 변경 범위의 「고칠 파일」 확정 | 원인 분석(analyze-cause) | Claude 추천, 사람이 승인 |

## 목표

| 항목 | 지금 (원본) | 목표 |
|---|---|---|
| Python | 3.10.22 (`.venv`) | 3.12 |
| Django | 4.0.10 | 6.0.x |
| Wagtail | 2.16.3 | 8.1.x |

- 목표 판으로 한 번에 올린다(CLAUDE.md 「공통 규칙」).
- 원본 가상환경 `.venv`와 원본 출력은 비교 기준이라 그대로 둔다.

## 유지할 기능 (회귀 테스트: 올리기 전후 모두 통과)

`notes/request.md`의 8항목이 기준이고, 세부 줄은 `notes/keep.md`의 절이다. 기대값과 테스트 칸은 기능 중심 테스트에서 채운다.

| 번호 | 지킬 기능 (request.md) | 세부 (keep.md) | 기대값 (`tests/expected/`) | 테스트 |
|---|---|---|---|---|
| K1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | §1 공통 · §2 홈 · §6 갤러리 · 소개 · §9 오류 화면 | | |
| K2 | 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | §3 블로그 (⚠️ 태그 화면은 트리 순서) | | |
| K3 | 빵: 빵마다 원산지와 종류가 보인다 | §4 빵 (⚠️ `?page=&page=2` · 1쪽이어도 페이지 영역) | | |
| K4 | 매장: 영업시간과 영업 상태 문구가 보인다 | §5 매장 (⚠️ 화 · 목 항상 closed) | | |
| K5 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | §8 검색 (⚠️ "Bread" 라벨 · 트리 순서 · 페이지 링크 없음) | | |
| K6 | 문의: 문의를 보내면 감사 화면이 뜬다 | §7 문의 (메일 · 저장 키, ⚠️ subject 오류만 표시) | | |
| K7 | 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | §10 외부 연동 API (images · documents · find 포함) | | |
| K8 | 데이터: DB의 페이지와 이미지가 그대로다 | §11 데이터 (페이지 30 · 이미지 37 · 문서 0 · 스니펫 · 태그 · 문의 1건 · Site) | | |

## 완료 기준 — 모두 채워야 「올렸다」

| 번호 | 기준 | 확인 방법 (명령 또는 화면) | 통과 조건 |
|---|---|---|---|
| D1 | 목표 판이 설치되어 있다 | 새 가상환경의 Python으로 `python -c "import sys, django, wagtail; print(sys.version, django.__version__, wagtail.__version__)"` | `3.12.x 6.0.x 8.1.x` |
| D2 | 설치에 충돌이 없다 | 새 가상환경에서 `pip check` | 충돌 없음 |
| D3 | Django 점검을 통과한다 | `manage.py check` · production 설정으로 `manage.py check` | 오류 0 |
| D4 | 모델과 마이그레이션이 맞다 | `manage.py makemigrations --check --dry-run` | `No changes detected` |
| D5 | 원본 DB 사본에 마이그레이션이 적용된다 | 원본 `bakerydemodb`의 **사본**에 `manage.py migrate` | 오류 0, K8의 수가 그대로 |
| D6 | 유지할 기능 테스트가 모두 통과한다 | `manage.py test` | 실패 0 **이고 실행한 테스트 수가 0보다 크다**. K1–K8마다 테스트가 1개 이상 있다 |
| D7 | 기대값이 그대로다 | `git diff <기대값을 커밋한 기준> -- tests/expected/` | 출력 없음 |
| D8 | 문제 기록이 풀렸다 | `notes/problems.md` P1–P15의 「확인 방법」 | 각 문제의 「완료 상태」에 닿았다(뺀 문제는 이유가 적혀 있다) |
| D9 | 리뷰에 필수 수정이 없다 | review-diff 스킬 | 「필수 수정: 없음」 |

## 변경 범위

### 고칠 파일 (후보 — 원인 분석에서 문제마다 확정한다)

| 파일 | 문제 | 비고 |
|---|---|---|
| `requirements/base.txt` · `requirements/production.txt` | P2 · P3 · P12 · P13 · P15 | 묻고 고친다(CLAUDE.md 「폴더」) |
| `runtime.txt` · `Dockerfile` | P1 | |
| `bakerydemo/settings/base.py` · `bakerydemo/settings/dev.py` · `bakerydemo/settings/production.py` | P3 · P4 · P7 · P10 · P11 · P12 · P13 | |
| `bakerydemo/urls.py` | P3 · P4 | |
| `bakerydemo/search/views.py` | P4 · P8 | 화면 출력은 그대로 |
| `bakerydemo/base/models.py` · `bakerydemo/blog/models.py` · `bakerydemo/breads/models.py` · `bakerydemo/locations/models.py` | P4 · P5 · P6 | import와 패널만. 화면에 쓰이는 메서드(`is_open` · `get_posts` · `get_child_tags` 등)의 동작은 그대로 |
| `bakerydemo/base/blocks.py` · `bakerydemo/base/templatetags/navigation_tags.py` · `bakerydemo/base/management/commands/load_initial_data.py` | P4 | import만 |
| `bakerydemo/base/wagtail_hooks.py` | P7 | |
| `bakerydemo/*/migrations/*.py` (기존 16개는 경로만) · 새 마이그레이션 | P4 · P6 | |
| `bakerydemo/base/fixtures/bakerydemo.json` | P9 | 옮겨진 모델 이름만. 데이터 값은 그대로 |
| `bakerydemo/templates/includes/head.html` | P11 | 아이콘 CSS를 불러오는 줄만 |

### 고치지 않을 파일

| 파일 · 폴더 | 이유 |
|---|---|
| `tests/expected/` | 2022년 원본 출력 = 정답 (CLAUDE.md 「폴더」) |
| `.venv/` | 원본 출력을 내는 기준 환경 |
| `bakerydemodb` · `bakerydemo/media/` | 원본 데이터. 마이그레이션은 사본에서 확인한다(D5) |
| `bakerydemo/templates/` 중 `includes/head.html` 밖의 모든 템플릿 | 화면 출력이 원본과 같아야 한다(⚠️ 동작 포함) |
| `bakerydemo/static/` | 화면 모양이 원본과 같아야 한다. P11에서 아이콘 파일이 필요하면 먼저 묻는다 |
| `bakerydemo/api.py` | API v2는 8.1에서 그대로 동작한다(gap B5는 올리지 않음) |
| `notes/request.md` · `notes/keep.md` | 사람이 정한 기준 |
| `CLAUDE.md` · `.claude/` · `harness/CONTRACT.md` | 사람이 정한 규칙(`.claude/`는 묻고 고친다) |
| `..\setup\` (키트) | 저장소 밖 |

## 하지 말 것

- 기대값(`tests/expected/`) 수정, 테스트가 실패할 때 테스트나 기대값 고치기(CLAUDE.md 「공통 규칙」)
- 원본 `.venv` · `bakerydemodb`를 바꾸는 명령
- 요청받지 않은 커밋, 태그
