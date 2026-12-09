# 문제 기록 초안 — Wagtail 8.1 · Django 6 · Python 3.12로 올리기

- 출처: [gap.md](gap.md)의 차이 분석 · [keep.md](keep.md)의 유지할 기능 · [request.md](request.md)
- 올린 기준: **올리기를 막는 줄**(gap A)과 **keep.md의 기능을 깨뜨릴 수 있는 줄**(gap B 중 일부)
- 이 문서는 초안이다. 무엇을 실제로 올릴지는 따로 고른다
- keep.md의 ⚠️ 항목은 모두 "지금 동작대로 유지"로 정해져 있다. 어느 문제를 풀든 그 동작을 바꾸지 않는 것이 완료 조건에 포함된다

## 한눈에 보기

| # | 문제 | gap 줄 | 종류 | 함께 풀 문제 |
|---|------|--------|------|--------------|
| P1 | 실행 환경이 Python 3.9 / 3.10이다 | A1 | 막음 | P2 |
| P2 | 패키지 버전이 옛 판에 고정되어 있다 | A2 | 막음 | P1, P3, P12, P13, P15 |
| P3 | debug_toolbar 3.x를 늘 불러온다 | A8 | 막음 | P2 |
| P4 | `wagtail.core` 옛 경로를 쓴다 | A3 | 막음 | P5, P6 |
| P5 | 옛 편집 패널 클래스를 쓴다 | A4 | 막음 | P4 |
| P6 | 본문 StreamField 저장 형식이 JSON으로 바뀐다 | B1 | 깨뜨림 | P4, P9 |
| P7 | `wagtail.contrib.modeladmin`을 쓴다 | A5 | 막음 | — |
| P8 | 옛 위치의 `Query`를 쓰고, 검색 조회수 기록이 옮겨진다 | A6, B3 | 막음 + 깨뜨림 | P9, P10 |
| P9 | 초기 데이터 픽스처가 옛 모델을 담고 있다 | A10 | 막음 | P6, P8 |
| P10 | 검색 결과 집합이 달라질 수 있다 | B2 | 깨뜨림 | P8 |
| P11 | `wagtailfontawesome` 때문에 모든 화면이 500이 되고, 아이콘이 사라질 수 있다 | A7, B4 | 막음 + 깨뜨림 | — (A7과 B4는 한 번에 풀어야 한다) |
| P12 | production이 Elasticsearch 5 백엔드를 쓴다 | A9 | 막음 (production) | P2, P10 |
| P13 | production 저장소 설정이 오류 없이 무시된다 | B7 | 깨뜨림 (production) | P2 |
| P14 | 문의 폼 HTML과 보내는 메일 형식이 바뀔 수 있다 | B8 | 깨뜨림 | — |
| P15 | 블로그 태그 정렬이 taggit 비교 연산에 기댄다 | B10 | 깨뜨림 | P2 |

**함께 풀어야 하는 묶음**

- **환경 묶음 P1 · P2 · P3:** 새 Python과 새 패키지 판은 따로 설치할 수 없다. 패키지 판을 정하는 동안 P12, P13, P15의 패키지도 함께 정해진다
- **경로 · 데이터 묶음 P4 · P5 → P6:** 경로를 고치지 않으면 `makemigrations`가 돌지 않는다. P6의 마이그레이션은 P4와 P5가 끝난 뒤에야 만들 수 있다
- **검색 묶음 P8 · P9 · P10:** `Query` 모델이 옮겨지면 픽스처의 `wagtailsearch.query`도 같이 바뀌어야 하고, 검색 인덱스도 다시 만들어야 한다
- **P11:** A7(500)만 고치고 B4(아이콘)를 놓치면 푸터와 브레드크럼 아이콘이 조용히 사라진다. 한 문제로 다룬다

---

## 문제

### P1. 실행 환경이 Python 3.9 / 3.10이다

- **gap:** A1
- **근거:** `runtime.txt:1` (python-3.10.2) · `Dockerfile:1`, `:33` (python:3.9) · 로컬 `.venv`도 Python 3.10이다
- **왜 문제인가:** Wagtail 8.1은 Python 3.10을 지원하지 않고, Django 6은 3.12 이상에서만 돈다. 이대로는 설치 자체가 되지 않는다
- **완료 상태:** 로컬 venv, `runtime.txt`, `Dockerfile`이 모두 Python 3.12를 가리킨다
- **확인 방법:**
  1. `python --version` → `3.12.x`가 나온다
  2. `runtime.txt`와 `Dockerfile`의 `FROM`에서 3.12를 눈으로 확인한다
  3. Docker를 쓴다면 `docker build .`가 끝까지 성공한다
- **함께 풀 문제:** P2

### P2. 패키지 버전이 옛 판에 고정되어 있다

- **gap:** A2
- **근거:** `requirements/base.txt:1` (Django<4.1), `:3` (wagtail<2.17), `:4` (wagtailfontawesome<1.2), `:5` (debug-toolbar<4) · `requirements/production.txt:2` (elasticsearch 5.5.3), `:7` (whitenoise<5.1), `:8-10`, `:12` (2019년 판 boto3, google-cloud-storage, django-storages, botocore)
- **왜 문제인가:** 이대로는 Wagtail 8.1과 Django 6을 설치할 수 없다
- **완료 상태:** 새 Python 3.12 venv에서 `requirements.txt` 전체(production 포함)가 오류 없이 설치되고, 설치된 판이 Wagtail 8.1.x와 Django 6.0.x다
- **확인 방법:**
  1. 빈 Python 3.12 venv에서 `pip install -r requirements.txt` → 오류 없이 끝난다
  2. `python -c "import wagtail, django; print(wagtail.__version__, django.__version__)"` → `8.1.x 6.0.x`
  3. `pip check` → 충돌이 없다
- **함께 풀 문제:** P1, P3, P12, P13, P15

### P3. debug_toolbar 3.x를 늘 불러온다

- **gap:** A8
- **근거:** `bakerydemo/urls.py:5`, `:24` · `bakerydemo/settings/base.py:66`, `:78` · `requirements/base.txt:5`
- **왜 문제인가:** 3.x는 Django 6을 지원하지 않는다. 설정과 URL이 개발용 도구를 production에서도 불러와서, 이 하나 때문에 서버 전체가 시작되지 않을 수 있다
- **완료 상태:** dev 설정에서는 debug_toolbar가 Django 6 지원 판으로 동작한다. production 설정으로도 서버가 시작된다
- **확인 방법:**
  1. `python manage.py check` → 오류가 없다
  2. `DJANGO_SETTINGS_MODULE=bakerydemo.settings.production python manage.py check` → 오류가 없다
  3. dev로 `runserver`를 띄우고 `/`가 열린다
- **함께 풀 문제:** P2

### P4. `wagtail.core` 옛 경로를 쓴다

- **gap:** A3
- **근거:** `bakerydemo/settings/base.py:60` · `bakerydemo/urls.py:9` · `bakerydemo/search/views.py:5` · `bakerydemo/base/templatetags/navigation_tags.py:3` · `bakerydemo/base/blocks.py:3` · `bakerydemo/base/models.py:16-17` · `bakerydemo/blog/models.py:14-15` · `bakerydemo/breads/models.py:10-11` · `bakerydemo/locations/models.py:9`, `:11` · `bakerydemo/base/management/commands/load_initial_data.py:8` · 마이그레이션 16개(예: `bakerydemo/base/migrations/0001_initial.py:8-9`)
- **왜 문제인가:** Wagtail 5.0에서 옛 경로가 없어져 import 단계에서 실패한다. 모든 화면이 열리지 않는다
- **완료 상태:** 저장소 안에 `wagtail.core`가 한 줄도 남지 않는다(마이그레이션 포함). 앱 설정은 `'wagtail'`을 쓴다
- **확인 방법:**
  1. `grep -rn "wagtail.core" bakerydemo` → 결과가 없다
  2. `python manage.py check` → 오류가 없다
  3. `python manage.py migrate --plan` → 오류 없이 계획이 나온다
- **함께 풀 문제:** P5(같은 파일들을 고친다. Wagtail의 `updatemodulepaths` 명령으로 함께 처리할 수 있다), P6

### P5. 옛 편집 패널 클래스를 쓴다

- **gap:** A4
- **근거:** `bakerydemo/base/models.py:8-19` · `bakerydemo/blog/models.py:13`, `:16`, `:18` · `bakerydemo/breads/models.py:7-8`, `:14` · `bakerydemo/locations/models.py:10`, `:13`
- **왜 문제인가:** `edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`이 없어져 모델 import가 실패한다. 관리 화면만이 아니라 모든 화면이 열리지 않는다
- **완료 상태:** 모델이 `wagtail.admin.panels`의 `FieldPanel`과 `InlinePanel` 등만 쓴다. 관리자에서 각 페이지 타입의 편집 화면이 열리고, 필드 구성이 지금과 같다
- **확인 방법:**
  1. `grep -rnE "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" bakerydemo` → 결과가 없다
  2. `python manage.py check` → 오류가 없다
  3. 관리자에서 홈, 블로그 글, 빵, 매장, 문의 페이지의 편집 화면을 하나씩 연다 → 이미지 선택, 본문 블록, 저자 선택이 보인다
- **함께 풀 문제:** P4

### P6. 본문 StreamField 저장 형식이 JSON으로 바뀐다

- **gap:** B1
- **근거:** `bakerydemo/base/models.py:124`, `:174`, `:306`, `:350` · `bakerydemo/blog/models.py:70` · `bakerydemo/breads/models.py:101` · `bakerydemo/locations/models.py:142`
- **왜 문제인가:** 컬럼 변환 마이그레이션에서 기존 본문 데이터가 잘못 바뀌면 모든 페이지 본문(keep §2–§7)과 데이터(keep §11)가 깨진다
- **완료 상태:** 변환 마이그레이션이 저장소에 있고 적용되어 있다. 올리기 전에 복사해 둔 DB에서 모든 페이지 본문이 지금과 같은 블록 수와 내용으로 렌더링된다
- **확인 방법:**
  1. `python manage.py makemigrations --check --dry-run` → "No changes detected"
  2. 올리기 전 DB 사본으로 `python manage.py migrate` → 오류가 없다
  3. 블로그 글 6개, 빵 1개, 매장 1개, 소개, 문의 화면을 열어 본문(문단, 이미지와 "캡션 - 출처", h3 제목, 인용)을 올리기 전 화면과 비교한다
- **함께 풀 문제:** P4(경로가 먼저 고쳐져야 한다), P9(픽스처의 본문도 문자열이다)

### P7. `wagtail.contrib.modeladmin`을 쓴다

- **gap:** A5
- **근거:** `bakerydemo/settings/base.py:57` · `bakerydemo/base/wagtail_hooks.py:1-2`, `:71-72`
- **왜 문제인가:** Wagtail 6.0에서 본체에서 빠져, 앱 로딩 단계에서 서버 전체가 멈춘다
- **완료 상태:** modeladmin 없이 서버가 시작된다. 관리자에서 빵 분류(재료, 종류, 원산지)와 People, FooterText를 지금처럼 목록으로 보고 고칠 수 있다
- **확인 방법:**
  1. `grep -rn modeladmin bakerydemo` → 결과가 없거나, 별도 패키지로 옮겨 쓴 곳만 나온다
  2. `python manage.py check` → 오류가 없다
  3. 관리자 메뉴에서 "Bread Categories"와 "Bakery Misc"(또는 이를 대신하는 메뉴)를 열고, 원산지 하나를 고쳐 저장한 뒤 빵 상세 화면의 Origin에 반영되는지 본다
- **함께 풀 문제:** —

### P8. 옛 위치의 `Query`를 쓰고, 검색 조회수 기록이 옮겨진다

- **gap:** A6, B3
- **근거:** `bakerydemo/search/views.py:6`, `:38-41` → `bakerydemo/urls.py:12`가 이 뷰를 import한다
- **왜 문제인가:** `wagtail.search.models.Query`가 없어서 URL 설정 전체가 로딩되지 않는다. 검색뿐 아니라 **모든 화면이 500**이 된다. 고친 뒤에도 조회수가 쌓이는 테이블이 search_promotions로 바뀌므로, 기존 기록이 옮겨지지 않으면 keep §8의 숨은 결과가 사라진다
- **완료 상태:** `/search/?q=bread`가 열리고, 검색할 때마다 search_promotions의 `Query`에 조회수가 쌓인다. 기존 기록 3건이 옮겨져 있다
- **확인 방법:**
  1. `/`와 `/search/?q=bread`가 모두 열린다
  2. 검색 전후로 `python manage.py shell -c "from wagtail.contrib.search_promotions.models import Query; print([(q.query_string, q.hits) for q in Query.objects.all()])"`를 실행해 `bread`의 조회수가 1 늘었는지 본다
  3. 같은 명령으로 기존 3건이 보이는지 본다
- **함께 풀 문제:** P9(픽스처의 `wagtailsearch.query`), P10

### P9. 초기 데이터 픽스처가 옛 모델을 담고 있다

- **gap:** A10
- **근거:** `bakerydemo/base/fixtures/bakerydemo.json` (`wagtailsearch.query` 3건, `wagtailsearch.querydailyhits` 3건) · `bakerydemo/base/management/commands/load_initial_data.py:41` · `.travis.yml:25`
- **왜 문제인가:** 모델이 옮겨져서 `loaddata`가 실패한다. 새 DB를 만들 때와 CI에서 keep §11의 데이터(페이지 30개, 이미지 37개 등)를 만들 수 없다
- **완료 상태:** 빈 DB에서 `load_initial_data`가 성공한다. 만들어진 데이터가 keep §11의 수와 같다
- **확인 방법:**
  1. 새 SQLite 파일을 가리키게 하고 `python manage.py migrate && python manage.py load_initial_data` → 오류가 없다
  2. `/api/v2/pages/` → `total_count` 30, `/api/v2/images/` → 37
  3. 아무 블로그 글이나 열어 본문이 나오는지 본다(P6의 문자열 본문 확인)
- **함께 풀 문제:** P6, P8

### P10. 검색 결과 집합이 달라질 수 있다

- **gap:** B2
- **근거:** `bakerydemo/search/views.py:26-36` · `bakerydemo/settings/base.py:182` (`'INDEX'`)
- **왜 문제인가:** 8.0에서 `INDEX`가 `INDEX_PREFIX`로 바뀌었다. 인덱스를 다시 만들어야 하고, 매칭 방식이 달라지면 keep §8의 "같은 검색어로 같은 결과" 조건이 깨진다
- **완료 상태:** 설정이 `INDEX_PREFIX`를 쓰고 인덱스가 다시 만들어져 있다. 기준 검색어의 결과 목록이 올리기 전과 같다. 결과 순서(트리 순서)와 라벨("Bread"에 콜론 없음)도 같다
- **확인 방법:**
  1. 올리기 전에 `/search/?q=bread`, `yeast`, `london`, `?q=`(빈 값), `?q=zzzz`(없는 말)의 결과를 저장해 둔다
  2. 올린 뒤 `python manage.py update_index`를 실행한다
  3. 같은 주소들을 다시 열어 결과 제목, 순서, 라벨, 안내 문구를 비교한다
- **함께 풀 문제:** P8, P12(production 백엔드)

### P11. `wagtailfontawesome` 때문에 모든 화면이 500이 되고, 아이콘이 사라질 수 있다

- **gap:** A7, B4
- **근거:**
  - `bakerydemo/settings/base.py:65` · `bakerydemo/templates/includes/head.html:31`
  - 패키지의 `wagtail_hooks.py:2` (`pkg_resources`), `:10` (`wagtail.core`) · `templatetags/wagtailfontawesome.py:13` (인자 없는 `format_html`)
  - 아이콘을 쓰는 곳: `bakerydemo/templates/includes/footer.html:10-27` · `bakerydemo/templates/tags/breadcrumbs.html:11`
- **왜 문제인가:** 패키지가 import되지 않거나, 템플릿 태그가 Django 6에서 TypeError를 내서 모든 화면이 500이 된다. 패키지만 빼면 화면은 열리지만 Font Awesome 4 CSS가 없어져 keep §1의 푸터 아이콘(GitHub, Twitter, 링크)과 브레드크럼 🏠 아이콘이 사라진다
- **완료 상태:** 모든 화면이 열리고, 푸터 아이콘 3개와 브레드크럼 홈 아이콘이 올리기 전과 같은 모양으로 보인다
- **확인 방법:**
  1. `/`와 `/breads/anpan/`이 열린다
  2. 두 화면을 올리기 전 화면과 나란히 놓고 푸터 동그라미 아이콘 3개와 브레드크럼 🏠을 비교한다
  3. 브라우저 개발자 도구의 Network 탭에서 Font Awesome CSS와 글꼴 파일이 404 없이 받아지는지 본다
- **함께 풀 문제:** — (A7과 B4는 한 문제로 함께 푼다)

### P12. production이 Elasticsearch 5 백엔드를 쓴다

- **gap:** A9
- **근거:** `bakerydemo/settings/production.py:51`, `:54`, `:62` · `requirements/production.txt:2`
- **왜 문제인가:** `ELASTICSEARCH_ENDPOINT`가 설정된 production은 서버가 시작되지 않는다. keep §8의 "Elasticsearch일 때 모든 타입을 검색하고 나머지는 Bread" 동작도 확인할 수 없다
- **완료 상태:** 현행 Wagtail이 지원하는 ES 백엔드와 클라이언트로 바뀌어 있다. `ELASTICSEARCH_ENDPOINT`를 준 production 설정으로 서버가 시작되고 검색이 된다
- **확인 방법:**
  1. 로컬에 Elasticsearch를 띄우고 `ELASTICSEARCH_ENDPOINT=localhost DJANGO_SETTINGS_MODULE=bakerydemo.settings.production python manage.py check` → 오류가 없다
  2. 같은 설정으로 `update_index` 후 `/search/?q=bread`를 연다 → 홈, 갤러리 같은 다른 타입도 결과에 나오고, 라벨은 "Bread"다(유지하기로 한 동작)
  3. ES 없이 production 설정으로 `check`를 돌려도 오류가 없다
- **함께 풀 문제:** P2, P10

### P13. production 저장소 설정이 오류 없이 무시된다

- **gap:** B7
- **근거:** `bakerydemo/settings/production.py:92`, `:101`, `:110`
- **왜 문제인가:** Django 5.1부터 `DEFAULT_FILE_STORAGE`와 `STATICFILES_STORAGE`가 무시된다. S3를 쓰는 production에서 이미지는 로컬에 저장되는데 `MEDIA_URL`은 S3를 가리켜서 keep §9 · §10의 이미지가 깨진다. 정적 파일의 압축과 해시 이름도 사라진다
- **완료 상태:** 설정이 `STORAGES`를 쓴다. production에서 정적 파일이 해시가 붙은 이름으로 나가고, 버킷 환경변수를 주면 업로드한 이미지가 버킷에 저장되어 화면에 보인다
- **확인 방법:**
  1. `grep -nE "DEFAULT_FILE_STORAGE|STATICFILES_STORAGE" bakerydemo/settings` → 결과가 없다
  2. production 설정으로 `python manage.py collectstatic --noinput` 후 `collect_static/staticfiles.json`이 생겼는지 본다
  3. (버킷이 있으면) `AWS_STORAGE_BUCKET_NAME`을 주고 관리자에서 이미지를 올린 뒤, 화면의 이미지 URL이 버킷 주소이고 실제로 열리는지 본다
- **함께 풀 문제:** P2(django-storages, whitenoise 판)

### P14. 문의 폼 HTML과 보내는 메일 형식이 바뀔 수 있다

- **gap:** B8
- **근거:** `bakerydemo/templates/base/form_page.html:36-46` · `bakerydemo/base/models.py:342`
- **왜 문제인가:** keep §7은 입력란 5개, 필수 `*`, 감사 화면, 메일(받는 사람, 보내는 사람, 제목, "라벨: 값" 본문), `clean_name` 키로 저장되는 것을 유지하라고 한다. Django와 Wagtail의 폼 렌더링과 메일 구현이 바뀌면서 이 중 일부가 달라질 수 있다
- **완료 상태:** 입력란, 감사 화면, 저장 키, 메일 헤더가 지금과 같다. 메일 본문의 차이(있다면)가 기록되어 있다. 오류 문구가 `subject` 필드 것만 보이는 동작도 그대로다(유지하기로 한 동작)
- **확인 방법:**
  1. 올리기 전후로 `/contact-us/`에서 같은 내용으로 문의를 보내고, `runserver` 콘솔에 찍힌 메일 전체를 저장해 비교한다
  2. 감사 화면 문구를 비교한다
  3. 관리자 Forms → Contact us 제출 목록에서 열 이름이 subject, your_name, your_email, purpose, body인지 본다
  4. 이메일 칸을 비우고 보내 본다 → 폼이 다시 나오고 오류 문구는 보이지 않는다
- **함께 풀 문제:** —

### P15. 블로그 태그 정렬이 taggit 비교 연산에 기댄다

- **gap:** B10
- **근거:** `bakerydemo/blog/models.py:218` (`sorted(set(tags))`)
- **왜 문제인가:** 새 taggit에서 `Tag.__lt__`가 없으면 `/blog/`가 TypeError로 500이 되거나, keep §3의 태그 이름순이 깨진다
- **완료 상태:** `/blog/`의 태그 목록이 baking, dessert, fermentation, fire, grain, sandwich, soda, yeast 순서로 나온다
- **확인 방법:**
  1. `/blog/`를 열어 태그 순서를 본다
  2. `python -c "import taggit.models as m; print(hasattr(m.TagBase, '__lt__'))"` → `True`
- **함께 풀 문제:** P2(taggit 판)

---

## 올리지 않은 줄

| gap 줄 | 무엇 | 올리지 않은 이유 |
|--------|------|------------------|
| B5 | 외부 API v2가 폐지 수순에 들어갔다 | 목표인 8.1에서는 v2가 그대로 동작하고 경고도 8.2부터라 이번 업그레이드에서 깨지지 않는다(9.0 대비는 별도 과제다). 응답이 같은지는 keep §10의 기준 JSON 비교로 확인한다 |
| B6 | sitemap에 모든 언어의 페이지가 들어간다 | 지금 페이지가 모두 en이라 sitemap 결과가 바뀌지 않는다 |
| B9 | 이미지 rendition이 새로 만들어진다 | keep §9는 파일명 변경을 허용한다. 8.0의 포맷 변환 변경은 JPEG가 아닌 이미지에만 해당하는데, 지금 이미지는 모두 JPEG다 |
| B11 | 날짜와 시각 표기 (`USE_L10N`) | 지금도 `USE_L10N = True`라 Django 5.0 이후의 "늘 지역화" 동작과 같다. 표기는 바뀌지 않는다. 남은 설정 줄은 무시될 것으로 보지만 확인하지는 않았다(P4 확인 방법의 `manage.py check`에서 함께 드러난다) |
