# 업그레이드 갭 — Wagtail 8.1 · Django 6 · Python 3.12

- 기준선: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10 (2026-12-09 확인)
- 결론: **지금 코드로는 서버가 아예 시작되지 않는다.** A3, A5, A6, A7은 하나만 남아 있어도 모든 화면이 열리지 않는다
- 근거: 저장소 코드, `.venv`에 설치된 패키지 소스, 픽스처를 직접 읽었다. Wagtail 8.0 · 8.1은 공식 릴리스 노트를 읽었다
- "확인" 칸: **노트** = 릴리스 노트로 확인 · **코드** = 코드에서 직접 확인 · **지식** = 앞선 판(3.0 · 5.0 · 6.0)과 Django 5.x · 6.0의 제거 일정에 대한 지식(노트 미확인)
- `keep.md` 칸은 [keep.md](keep.md)의 절 번호다

## A. 올리기를 막는 것 (설치나 서버 시작 단계에서 멈춤)

| # | 무엇 | 근거 (파일:줄) | 언제 · 왜 | 영향 | 확인 |
|---|------|----------------|-----------|------|------|
| A1 | 실행 환경이 Python 3.9 / 3.10이다 | `runtime.txt:1` (python-3.10.2) · `Dockerfile:1`, `:33` (python:3.9) | Wagtail 8.1은 Python 3.10 지원을 끊었고, Django 6은 3.12 이상만 돈다 | 배포 전체 | 노트 |
| A2 | 패키지 버전이 옛 판에 고정되어 있다 | `requirements/base.txt:1` (Django<4.1), `:3` (wagtail<2.17), `:4` (wagtailfontawesome<1.2), `:5` (debug-toolbar<4) · `requirements/production.txt:2` (elasticsearch 5.5.3), `:7` (whitenoise<5.1), `:8-10`, `:12` (2019년 판 boto3, google-cloud-storage, django-storages, botocore) | 이대로는 목표 판을 설치할 수 없다 | 설치 단계 | 코드 |
| A3 | `wagtail.core` 경로를 쓴다 | `bakerydemo/settings/base.py:60` · `bakerydemo/urls.py:9` · `bakerydemo/search/views.py:5` · `bakerydemo/base/templatetags/navigation_tags.py:3` · `bakerydemo/base/blocks.py:3` · `bakerydemo/base/models.py:16-17` · `bakerydemo/blog/models.py:14-15` · `bakerydemo/breads/models.py:10-11` · `bakerydemo/locations/models.py:9`, `:11` · `bakerydemo/base/management/commands/load_initial_data.py:8` · **마이그레이션 16개**(예: `bakerydemo/base/migrations/0001_initial.py:8-9`) | Wagtail 3.0에서 이름이 바뀌었고 5.0에서 옛 경로가 없어졌다. import 단계에서 실패한다 | 모든 화면 | 지식 |
| A4 | 옛 편집 패널 클래스를 쓴다(`edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`) | `bakerydemo/base/models.py:8-19` · `bakerydemo/blog/models.py:13`, `:16`, `:18` · `bakerydemo/breads/models.py:7-8`, `:14` · `bakerydemo/locations/models.py:10`, `:13` | 3.0에서 폐지 예고, 5.0에서 없어졌다. 모델 import가 실패한다 | 모든 화면(관리 화면만의 문제가 아니다) | 지식 |
| A5 | `wagtail.contrib.modeladmin`을 쓴다 | `bakerydemo/settings/base.py:57` · `bakerydemo/base/wagtail_hooks.py:1-2`, `:71-72` | Wagtail 6.0에서 본체에서 빠졌다(별도 패키지나 SnippetViewSet으로 옮겨야 한다). 앱 로딩이 실패한다 | 모든 화면 | 지식 |
| A6 | 옛 위치의 `wagtail.search.models.Query`를 쓴다 | `bakerydemo/search/views.py:6`, `:38-41` → `bakerydemo/urls.py:12`가 이 뷰를 import한다 | 5.0에서 search_promotions로 옮겨졌고 6.0에서 옛 경로가 없어졌다. **URL 설정 전체를 불러오지 못해 검색만이 아니라 모든 화면이 500**이 된다 | 모든 화면, keep §8 | 지식 |
| A7 | `wagtailfontawesome` 1.1.4를 쓴다 | `bakerydemo/settings/base.py:65` · `bakerydemo/templates/includes/head.html:31` · 패키지의 `wagtail_hooks.py:2` (`pkg_resources`), `:10` (`wagtail.core`) · `templatetags/wagtailfontawesome.py:13` (인자 없는 `format_html`) | 세 군데서 터진다: ① Python 3.12 venv에는 setuptools가 기본으로 없어 `pkg_resources`가 없다 ② `wagtail.core`를 import한다 ③ Django 6.0에서는 인자 없이 `format_html`을 부르면 TypeError다. ③ 때문에 **모든 화면이 500**이 된다 | 모든 화면, keep §1(아이콘) | 코드, 지식 |
| A8 | debug_toolbar 3.x를 늘 불러온다 | `bakerydemo/urls.py:5`, `:24` · `bakerydemo/settings/base.py:66`, `:78` | Django 6을 지원하는 판이 필요하다. 지금은 production에서도 불러온다 | 모든 화면 | 지식 |
| A9 | Elasticsearch 5 백엔드를 쓴다(production에서 `ELASTICSEARCH_ENDPOINT`가 있을 때) | `bakerydemo/settings/production.py:51`, `:54`, `:62` | ES5 백엔드는 현행 Wagtail에 없다. elasticsearch-py 8에는 `RequestsHttpConnection`도 없다 | production 서버 시작, keep §8 | 지식 |
| A10 | 초기 데이터 픽스처가 옛 모델을 담고 있다 | `bakerydemo/base/fixtures/bakerydemo.json` (`wagtailsearch.query` 3건, `wagtailsearch.querydailyhits` 3건) · `bakerydemo/base/management/commands/load_initial_data.py:41` · `.travis.yml:25` | 모델이 옮겨져서 `loaddata`가 실패한다. 새 DB 셋업과 CI가 멈춘다 | keep §11(DB를 새로 만들 때) | 코드, 지식 |

## B. 올리면 깨질 수 있는 기능 (돌기는 하지만 결과가 달라짐)

| # | 무엇 | 근거 (파일:줄) | 언제 · 왜 | keep.md | 확인 |
|---|------|----------------|-----------|---------|------|
| B1 | 페이지 본문 StreamField의 저장 형식이 text에서 JSON으로 바뀐다 | `bakerydemo/base/models.py:124`, `:174`, `:306`, `:350` · `bakerydemo/blog/models.py:70` · `bakerydemo/breads/models.py:101` · `bakerydemo/locations/models.py:142` | 새 판의 StreamField는 JSON 전용이라, `makemigrations`가 컬럼 변환 마이그레이션을 만들고 그때 기존 데이터를 변환한다. 픽스처의 본문도 문자열이라 다시 불러올 때 확인해야 한다 | §2–§7 본문, §11 | 지식 |
| B2 | 검색 결과 집합이 달라질 수 있다 | `bakerydemo/search/views.py:26-36` · `bakerydemo/settings/base.py:182` (`'INDEX'`) | 8.0에서 `INDEX` 옵션이 `INDEX_PREFIX`로 바뀌었다. 판을 올린 뒤 인덱스를 다시 만들어야(`update_index`) 하고, 매칭 결과는 기준값과 비교해야 한다 | §8 | 노트 (INDEX), 지식 |
| B3 | 검색 조회수가 다른 테이블에 기록된다 | `bakerydemo/search/views.py:38-41` | A6을 고치면 기록되는 곳이 search_promotions 테이블로 바뀐다. 기존 기록을 옮겨야 한다 | §8 (화면에 안 보이는 결과) | 지식 |
| B4 | 푸터와 브레드크럼의 아이콘이 사라질 수 있다 | `bakerydemo/templates/includes/footer.html:10-27` · `bakerydemo/templates/tags/breadcrumbs.html:11` · `bakerydemo/templates/includes/head.html:31` | A7을 고치느라 패키지를 빼면 Font Awesome 4 클래스(`fa fa-github`, `fa-home` 등)에 맞는 CSS가 없어진다 | §1 | 코드 |
| B5 | **외부 API v2가 폐지 수순에 들어갔다** | `bakerydemo/api.py:1-4`, `:14-16` | 8.1에서 예고됐다. 8.2부터 경고가 나오고 **9.0에서 없어진다**. 8.1에서는 아직 그대로 동작한다. 응답 meta 항목은 기준 JSON과 비교해야 한다 | §10 | 노트 |
| B6 | sitemap에 모든 언어의 페이지가 들어간다 | `bakerydemo/settings/base.py:189-191` · `bakerydemo/urls.py:21` | 8.1에서 바뀌었다. 지금은 en 페이지뿐이라 결과는 같지만, 번역 페이지가 생기면 달라진다 | §10 | 노트 |
| B7 | production 저장소 설정이 오류 없이 무시된다 | `bakerydemo/settings/production.py:92`, `:101`, `:110` | Django 5.1에서 `DEFAULT_FILE_STORAGE`와 `STATICFILES_STORAGE`가 없어지고 `STORAGES`로 바뀌었다. 그대로 두면 S3·GCS를 쓰지 않는데 `MEDIA_URL`은 S3를 가리켜서 **이미지가 깨진다**. 정적 파일의 압축과 해시 이름도 없어진다 | §9, §10 | 지식 |
| B8 | 문의 폼의 HTML과 보내는 메일 형식이 바뀔 수 있다 | `bakerydemo/templates/base/form_page.html:36-46` · `bakerydemo/base/models.py:342` | Django 5.0부터 필드에 `aria-describedby` 같은 속성이 붙는다. Wagtail 폼 메일 구현도 바뀌었다. 메일 본문은 기준값과 비교해야 한다 | §7 | 지식 |
| B9 | 이미지 rendition이 새로 만들어진다 | 템플릿의 `{% image %}` 전체 | 판을 올리면 rendition을 다시 만들고 파일명이 바뀐다. 8.0에서는 일부 포맷을 PNG로 바꾸지 않게 됐다. 지금 이미지는 JPEG라 영향이 작다 | §9 | 노트 |
| B10 | 블로그 태그 정렬이 taggit의 비교 연산에 기댄다 | `bakerydemo/blog/models.py:218` (`sorted(set(tags))`) | taggit을 올린 뒤에도 `Tag.__lt__`가 있는지 확인해야 한다 | §3 | 코드 |
| B11 | 날짜와 시각 표기 | `bakerydemo/settings/base.py:152` (`USE_L10N`) | Django 5.0에서 설정이 없어지고 지역화가 늘 켜진다. 지금도 True라 표기는 같아야 하지만, 기준값과 비교해야 한다 | §3 날짜, §5 시각 | 지식 |

## 출처

- [Wagtail 8.1 release notes](https://docs.wagtail.org/en/latest/releases/8.1.html)
- [Wagtail 8.0 release notes](https://docs.wagtail.org/en/latest/releases/8.0.html)
- [endoflife.date — Wagtail](https://endoflife.date/wagtail)
- [newreleases.io — wagtail 8.1](https://newreleases.io/project/pypi/wagtail/release/8.1)
