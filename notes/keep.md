# 유지할 기능 — bakerydemo를 현행 판으로 올린다

목표: Wagtail 8.1 · Django 6 · Python 3.12. 아래 기능은 올린 뒤에도 그대로여야 한다.

- 기준선: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10, 로컬 DB `bakerydemodb` (2026-12-09 확인)
- 범위: 유저가 쓰는 화면, 외부 연동 API, 화면에 바로 안 보이는 결과(보낸 문의 등), 데이터
- 관리자 화면은 범위 밖이다
- ⚠️ 표시는 **버그처럼 보이지만 지금 동작대로 유지하기로 정한 곳**이다(2026-12-09 결정, 맨 아래 "결정" 표). 올린 뒤 이 동작이 바뀌어 있으면 깨진 것으로 본다
- `근거:`가 달린 항목은 코드 대조 2차 점검에서 더한 것이다

## 요약 — `request.md`의 유지할 기능

| # | 기능 | 자세히 |
|---|------|--------|
| 1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | [1. 공통](#1-공통-모든-화면) |
| 2 | 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | [3. 블로그](#3-블로그-blog) |
| 3 | 빵: 빵마다 원산지와 종류가 보인다 | [4. 빵](#4-빵-breads) |
| 4 | 매장: 영업시간과 영업 상태 문구가 보인다 | [5. 매장](#5-매장-locations) |
| 5 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | [8. 검색](#8-검색-searchq) |
| 6 | 문의: 문의를 보내면 감사 화면이 뜬다 | [7. 문의](#7-문의-contact-us) |
| 7 | 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | [10. 외부 연동 API](#10-외부-연동-api) |
| 8 | 데이터: DB의 페이지와 이미지가 그대로다 | [11. 데이터](#11-데이터) |

`request.md`에 없던 화면과 접점(홈, 갤러리 · 소개, 오류 화면, images · documents API 등)은 각 절에서 **(추가)** 로 표시했다.

---

## 1. 공통 (모든 화면)

> 요청 1 — 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다

- [ ] 왼쪽 위 "The Wagtail Bakery" 로고를 누르면 `/`(홈)로 간다
- [ ] 위 메뉴: 홈 바로 아래 페이지 중 live이면서 "메뉴에 표시"가 켜진 것이 나온다. 지금은 Breads · Locations · Blog · Gallery · Contact us · About 순서다
- [ ] 메뉴 하위 항목이 있으면 드롭다운이 열리고, 지금 있는 구역의 메뉴는 `active`로 강조된다
- [ ] 좁은 화면에서는 ☰ 단추(`navbar-toggle`)로 메뉴가 펼쳐지고 접힌다. 이 동작은 Bootstrap 3 + jQuery 1.12.4 JS에 의존한다
- [ ] 헤더 검색창에 입력하고 Enter를 누르면 검색 결과로 간다. 폼은 `/search`로 GET을 보내고, 끝에 `/`가 붙은 `/search/`로 넘어가면서 `q`가 유지되어야 한다
- [ ] 브레드크럼: 2단계 아래 페이지(예: `/breads/anpan/`)에서는 🏠 > 상위 > 현재 페이지가 나오고, 홈과 1단계 페이지에서는 나오지 않는다
- [ ] 푸터: GitHub · Twitter · wagtail.org 아이콘 링크와 FooterText 스니펫 내용이 보인다. 아이콘은 `wagtailfontawesome`의 CSS에 의존한다
- [ ] `<title>`은 "Wagtail demo bakery " + seo_title 또는 제목이고, `meta description`은 search_description이다
- [ ] 메시지 영역: 블로그 태그 화면이 띄우는 알림이 다음 화면에 한 번 나온다
- [ ] 공개(live)되지 않은 초안 페이지는 메뉴, 목록, 홈 추천 구역, 검색 어디에도 나오지 않는다
  근거: `bakerydemo/base/templatetags/navigation_tags.py:42`, `:62` · `bakerydemo/blog/models.py:173`, `:207` · `bakerydemo/breads/models.py:183` · `bakerydemo/locations/models.py:117` · `bakerydemo/search/views.py:21-32`
- [ ] 편집자로 로그인하면 모든 공개 화면에 Wagtail 유저바(이 페이지 편집 바로가기)가 뜬다
  근거: `bakerydemo/templates/base.html:8`
- [ ] `<body>` class가 `template-<페이지 타입>`이다(예: `template-location-page`). `main.css`는 이 중 `.template-location-page` 하나에 기대고 있다
  근거: `bakerydemo/templates/base.html:7` · `bakerydemo/static/css/main.css` (`.template-location-page`)

## 2. 홈 `/` (추가)

- [ ] 히어로: 배경 이미지, 제목, hero_text, CTA 문구와 링크(링크가 없으면 문구만)
- [ ] 프로모: 이미지(200×200), 제목, 리치텍스트
- [ ] ⚠️ 프로모 문구는 `richtext`가 아니라 `|safe`로 출력된다. 리치텍스트 안의 내부 페이지 링크는 `<a linktype="page" id=…>`가 바뀌지 않고 그대로 나간다. 지금 데이터에는 링크가 없다
  근거: `bakerydemo/templates/base/home_page.html:34`
- [ ] ⚠️ 추천 구역 1(Breads): 하위 페이지를 **4개**까지 썸네일과 제목으로 보여 준다. 관리자 도움말에는 3개라고 되어 있다
- [ ] 본문 StreamField
- [ ] 추천 구역 2(Locations): 3개까지, 이미지 + 제목 + 소개 15단어
- [ ] 추천 구역 3: 6개까지, 이미지 + 제목
- [ ] 각 구역의 하위 페이지 순서는 트리 순서다

## 3. 블로그 `/blog/`

> 요청 2 — 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다

- [ ] 글 목록 위에 블로그 페이지 제목과 소개 문구가 나온다
  근거: `bakerydemo/templates/blog/blog_index_page.html:5` → `bakerydemo/templates/base/include/header-index.html:6-7`
- [ ] 글 목록은 **`date_published` 최신순**이다. 지금은 The Great Icelandic Baking Show → Desserts with Benefits → Bread and Circuses → The Joy of (Baking) Soda → The Greatest Thing Since Sliced Bread → Tracking Wild Yeast 순서다
- [ ] 카드 하나에 이미지(850×450), 제목, 소개 15단어, "날짜 by 저자1, 저자2"가 나온다
- [ ] 위쪽 태그 목록은 모든 글의 태그를 중복 없이 이름순으로 보여 준다(baking, dessert, fermentation, fire, grain, sandwich, soda, yeast)
- [ ] 태그를 누르면 `/blog/tags/<slug>/`로 가고, 그 태그의 글만 남으며 "Viewing all blog posts by <태그>"가 나온다
- [ ] ⚠️ 태그 화면의 글 순서는 **날짜순이 아니라 트리 순서**다. 예를 들어 yeast 태그는 Tracking Wild Yeast(01-12) → Bread and Circuses(02-14) → The Joy of (Baking) Soda(02-08) 순으로 나온다. 요청 2의 "순서 그대로"는 목록과 태그 화면 각각의 지금 순서를 뜻한다
- [ ] 없는 태그(`/blog/tags/xxx/`)로 가면 블로그 목록으로 돌아가고 `There are no blog posts tagged with "xxx"` 알림이 뜬다
- [ ] `/blog/tags/`로 가면 알림 없이 블로그 목록으로 돌아간다
- [ ] 태그는 있지만 글이 없으면 "Oh, snap. Looks like we were too busy baking to write any blog posts. Sorry." 문구가 나온다
- [ ] 글 상세(`/blog/<slug>/`): 히어로(이미지·제목·부제), 소개, 저자 아바타(50×50)와 이름, 게시일, 본문, "Tagged with:" 태그 버튼(태그 화면으로 연결)

## 4. 빵 `/breads/`

> 요청 3 — 빵: 빵마다 원산지와 종류가 보인다

- [ ] 목록 위에 페이지 제목과 소개 문구가 나온다
  근거: `bakerydemo/templates/breads/breads_index_page.html:8-9`
- [ ] 목록은 `first_published_at` 최신순으로 **한 페이지에 12개**다
- [ ] 카드 하나에 이미지(180×180), 이름, **Origin(원산지)**, **Type(종류)**가 나온다
- [ ] 페이지 번호 · previous · next가 동작하고, `?page=`가 숫자가 아니면 1페이지, 범위를 넘으면 마지막 페이지가 나온다
- [ ] ⚠️ 번호 링크의 형식은 `?page=&page=2`다. 지금은 마지막 값이 쓰여서 동작한다
- [ ] ⚠️ 페이지 이동 영역은 페이지가 2쪽 이상일 때가 아니라 **빵이 2개 이상**일 때 나온다. 지금은 빵 11개로 1쪽뿐인데도 previous · 1 · next(비활성)가 보인다
  근거: `bakerydemo/templates/breads/breads_index_page.html:41`
- [ ] 빵 상세: 제목, 이미지(폭 500), 소개, 본문, **Origin**, **Type**, Ingredients 목록
- [ ] 빵 상세 이미지가 넓은 화면에서는 오른쪽 열, 좁은 화면에서는 제목 아래에 나온다
  근거: `bakerydemo/templates/breads/bread_page.html:12`, `:28`

## 5. 매장 `/locations/`

> 요청 4 — 매장: 영업시간과 영업 상태 문구가 보인다

- [ ] 목록 위에 페이지 제목과 소개 문구가 나온다
  근거: `bakerydemo/templates/locations/locations_index_page.html:8-9`
- [ ] 목록은 **제목 알파벳순**이고 이미지(660×270), 이름, 주소, "Map" 버튼(`https://google.com/maps/?q=위도,경도`)이 나온다
- [ ] 매장 상세: 히어로 이미지와 제목, **영업 상태 문구** "This location is currently open" 또는 "Sorry, this location is currently closed"
- [ ] **Opening hours**: 요일 코드(MON, TUES, WED, THUR, FRI, SAT, SUN)와 "여는 시각 - 닫는 시각"이 나오고, `closed`가 켜진 날은 "Closed"가 나온다. 시각 표기 형식(예: `9 a.m.`)도 지금과 같아야 한다
- [ ] 영업시간 각 줄에 기계가 읽는 값 `<time itemprop="openingHours" datetime="MON: 09:00 - 17:00 UTC">`가 붙는다. 형식은 `요일: HH:MM - HH:MM UTC`이고, 시각이 비면 `--`가 들어간다
  근거: `bakerydemo/templates/locations/location_page.html:45` · `bakerydemo/locations/models.py:53-67`
- [ ] 주소(줄바꿈 유지), 본문, Google 지도(위도·경도 중심, 마커, 줌 15)
- [ ] ⚠️ `is_open`의 현재 동작:
  - `strftime('%a')`가 돌려주는 TUE · THU가 DB 값 TUES · THUR와 맞지 않아서 **화·목요일에는 항상 closed**로 나온다
  - `closed` 체크는 판정에 쓰이지 않는다
  - 시간대 정보 없이 `datetime.now()`를 쓴다

## 6. 갤러리 `/gallery/` · 소개 `/about/` (추가)

- [ ] 갤러리: 히어로, 소개, 선택한 컬렉션의 이미지(285×200)와 이미지 제목 캡션
- [ ] ⚠️ 갤러리 이미지 순서를 정하는 코드가 없어서 DB 기본 순서로 나온다. 올리기 전에 지금 순서를 기록해 두고, 올린 뒤 같은지 본다
  근거: `bakerydemo/base/templatetags/gallery_tags.py:11`
- [ ] 소개(StandardPage): 이미지(폭 500), 제목, 본문

## 7. 문의 `/contact-us/`

> 요청 6 — 문의: 문의를 보내면 감사 화면이 뜬다

- [ ] 히어로와 본문 아래에 관리자가 정의한 입력란이 나온다. 필수 항목에는 `*`, 도움말이 붙고, CSRF 토큰과 submit 버튼이 있다
- [ ] 입력란은 5개이고 모두 필수다: Subject, Your Name, Your Email(이메일 형식 검증), Purpose(드롭다운), Body(여러 줄)
  근거: `bakerydemo/base/models.py:330-339` · DB `contact-us`의 form_fields
- [ ] 보내면 **감사 화면**(thank_you_text)이 나온다
- [ ] 감사 화면은 리다이렉트 없이 같은 URL의 POST 응답으로 나온다. 그래서 새로고침하면 브라우저가 다시 보낼지 묻는다
  근거: `bakerydemo/base/models.py:342` (`AbstractEmailForm`)
- [ ] 제출 내용이 저장되고, to_address가 있으면 메일이 나간다
- [ ] **보낸 문의 → 메일**: 받는 사람 `us@example.com`, 보내는 사람 `you@example.com`, 제목 "Contact message from Wagtail Demo site", 본문은 "라벨: 값" 줄이다. dev와 production 모두 console 백엔드라 실제로 발송하지 않고 콘솔에 출력한다
  근거: `bakerydemo/base/models.py:360-365` · `bakerydemo/settings/dev.py:5` · `bakerydemo/settings/production.py:31` · DB의 FormPage 값
- [ ] **보낸 문의 → 저장**: 제출 내용은 필드의 `clean_name`(subject, your_name, your_email, purpose, body)을 키로 저장된다. 관리자 제출 목록과 CSV 내보내기의 열 이름이 이 키에 기댄다
  근거: `bakerydemo/base/migrations/0005_formfield_clean_name.py:15`
- [ ] ⚠️ 검증에 실패하면 폼이 다시 나오지만, 오류 문구는 `subject` 필드 것만 보인다. 다른 필드는 오류가 나도 문구가 없다

## 8. 검색 `/search/?q=`

> 요청 5 — 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다

- [ ] 맞는 **블로그 글 · 빵 · 매장**이 나온다. DB 백엔드에서는 BlogPage · BreadPage · LocationPage를 각각 검색해 합치고, 매장은 주소도 검색한다
- [ ] 같은 검색어(예: `bread`, `yeast`, `london`)로 나오는 결과 집합이 올리기 전과 같다
- [ ] 브라우저 탭 제목은 결과가 없으면 "Search", 있으면 "Search results"다
  근거: `bakerydemo/templates/search/search_results.html:4`
- [ ] 결과 위에 "You searched for “검색어”"가 나온다
  근거: `bakerydemo/templates/search/search_results.html:15`
- [ ] ⚠️ 결과마다 "Blog post:", "Location:", "Bread"(콜론 없음) 라벨, 링크, search_description이 나온다
- [ ] 한 페이지에 10개이고, 잘못된 page 값은 1페이지, 범위를 넘으면 마지막 페이지가 나온다
- [ ] ⚠️ 결과 화면에 **페이지 이동 링크가 없다**. 11번째 결과부터는 `?page=2`를 주소창에 직접 넣어야 보인다
  근거: `bakerydemo/search/views.py:48` · `search_results.html`에 pagination include가 없음
- [ ] 검색어가 없으면 "You didn't search for anything!", 결과가 없으면 "No results found"
- [ ] ⚠️ 결과 순서는 관련도가 아니라 트리 순서다
- [ ] ⚠️ production에서 `ELASTICSEARCH_ENDPOINT`가 있으면 **모든 페이지 타입**을 검색한다. 홈, 갤러리, 문의, 소개도 결과에 나오고 이들 라벨은 모두 "Bread"로 붙는다
  근거: `bakerydemo/search/views.py:17-21` · `bakerydemo/settings/production.py:48-87` · `bakerydemo/templates/search/search_results.html:24-25`
- [ ] 검색어 조회수 기록(`Query.add_hit`)은 화면에는 보이지 않지만 이 뷰 안에 있다. 새 판에서는 `wagtail.search.models.Query`가 없어서 **검색 화면 전체가 500 오류**가 날 수 있는 지점이다

## 9. 오류 화면 등 (추가)

- [ ] 없는 주소로 가면 404 화면이 공통 레이아웃과 "Page not found"로 나온다
- [ ] 500 화면은 단독 HTML이다
- [ ] Wagtail 리다이렉트(관리자에서 등록한 옛 주소에서 새 주소로)가 동작한다
- [ ] 이미지 rendition URL이 열린다. 파일명은 달라져도 되지만 크기와 자르기(fill-…-cNN)는 같아야 한다
- [ ] DEBUG일 때만 동작하는 주소가 셋 있다. production에서는 셋 다 없다
  - `/favicon.ico` → `static/img/bread-favicon.ico`(브라우저 탭 아이콘)
  - `/media/` 파일 제공
  - `/test404/` · `/test500/`

  근거: `bakerydemo/urls.py:28-49`

---

## 10. 외부 연동 API

> 요청 7 — 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다

**모델에 `api_fields`가 하나도 없어서** 모든 페이지 타입이 meta와 title만 내보낸다. 올리기 전에 지금 응답을 기준 JSON으로 저장해 두고, 올린 뒤 받은 응답과 기계적으로 비교한다.

### `GET /api/v2/pages/` (목록)

- [ ] 최상위 구조는 `{"meta": {"total_count": 30}, "items": [...]}`다
- [ ] 항목 하나는 `id`, `title`, `meta.{type, detail_url, html_url, slug, first_published_at, locale}`다
- [ ] `type` 값의 형식은 `app.Model`이다(예: `base.HomePage`, `breads.BreadsIndexPage`, `blog.BlogPage`). 앱 이름이나 모델 이름을 바꾸면 이 값이 깨진다
- [ ] `detail_url`과 `html_url`은 절대 URL이다(예: `http://127.0.0.1:8000/api/v2/pages/3/`, `http://127.0.0.1:8000/breads/`)
- [ ] 응답의 절대 URL(`detail_url`, `html_url`, `parent` 안의 URL) 호스트는 요청 주소가 아니라 **Wagtail Site 레코드**(`127.0.0.1:8000`, 기본 사이트)에서 온다. `WAGTAILAPI_BASE_URL`은 설정되어 있지 않다
  근거: DB `wagtailcore_site` · settings에 `WAGTAILAPI_BASE_URL` 없음
- [ ] `first_published_at`은 `2019-02-10T11:34:11.560000Z` 형식이고, `locale`은 `"en"`이다
- [ ] 초안이나 비공개 페이지는 API 목록에서 빠진다. 지금 `total_count` 30은 공개 페이지만 센 값이다
  근거: `bakerydemo/api.py:15` (`PagesAPIViewSet` 기본 동작)
- [ ] 쿼리 파라미터 `limit`, `offset`, `type=blog.BlogPage`, `fields=*`, `child_of`, `order`, `search`가 동작한다
- [ ] `fields=-title`처럼 필드를 빼는 형식도 동작한다
  근거: 로컬 응답
- [ ] 다국어가 켜져 있어서 `locale=`과 `translation_of=` 필터가 있다. 언어는 en, de, ar이다
  근거: `bakerydemo/settings/base.py:189-191`
- [ ] `fields=*`를 줘도 지금은 **추가 필드가 없다**. 새 판에서 필드가 새로 붙으면 응답이 바뀐 것이다

### `GET /api/v2/pages/<id>/` (상세)

- [ ] meta에 목록 항목에 더해 `show_in_menus`, `seo_title`, `search_description`, `alias_of`(null), `parent{id, meta{type, detail_url, html_url}, title}`가 있다

### `GET /api/v2/pages/find/`

- [ ] `?html_path=/breads/`로 부르면 302로 `/api/v2/pages/3/`로 보낸다
  근거: `bakerydemo/api.py:15` · 로컬 응답

### 함께 등록된 엔드포인트 (추가 — `bakerydemo/api.py`)

- [ ] `GET /api/v2/images/`: `id`, `title`, `meta.{type: "wagtailimages.Image", detail_url, tags, download_url}`. `download_url`은 `/media/original_images/…` 상대경로다. 총 37개
- [ ] `GET /api/v2/images/<id>/` 상세에는 목록에 없는 `width`와 `height`가 있다(예: id 8 → 300 × 282)
  근거: `bakerydemo/api.py:16` · 로컬 응답
- [ ] `GET /api/v2/documents/`: 같은 구조이고, 지금은 0개다

### 그 밖의 외부 접점 (추가)

- [ ] `/sitemap.xml`: 공개 페이지 URL이 모두 들어 있다(검색엔진용)
- [ ] `/documents/<id>/<파일명>`: 문서 다운로드
- [ ] Google Maps JS API(`GOOGLE_MAP_API_KEY`) 호출과 `callback=initMap`
- [ ] 본문의 embed 블록(YouTube 등 oEmbed)이 표시된다. 지금 콘텐츠에는 embed 블록이 없어서, 하나 넣어서 확인해야 한다
- [ ] production에서 `AWS_STORAGE_BUCKET_NAME`이나 `GS_BUCKET_NAME`이 있으면 이미지와 문서 파일이 S3나 GCS에 저장된다. S3일 때는 화면의 이미지 URL이 `https://<bucket>.s3.amazonaws.com/…`가 된다
  근거: `bakerydemo/settings/production.py:94-110`
- [ ] production에서 `DJANGO_SECURE_SSL_REDIRECT=on`이면 http 요청이 https로 넘어간다
  근거: `bakerydemo/settings/production.py:24`
- [ ] production의 정적 파일은 whitenoise가 압축하고 해시가 붙은 이름으로 내보낸다
  근거: `bakerydemo/settings/production.py:91-92`

## 11. 데이터

> 요청 8 — 데이터: DB의 페이지와 이미지가 그대로다

- [ ] 페이지 수: 30개(API `total_count`). 트리 경로(`/home/breads/…`, `/home/locations/…`, `/home/blog/…`, `/home/gallery/`, `/home/contact-us/`, `/home/about/`)가 그대로다
- [ ] 이미지 수: 37개. 원본 파일(`/media/original_images/…`)이 그대로 열린다
- [ ] 문서 수: 0개
- [ ] 스니펫이 그대로다: People(저자), FooterText(푸터), Country(원산지), BreadType(종류), BreadIngredient(재료). 화면의 저자, 푸터, Origin, Type, Ingredients가 여기서 나온다
  근거: `bakerydemo/base/models.py:27`, `:86` · `bakerydemo/breads/models.py:20`, `:41`, `:63`
- [ ] 블로그 태그 8개와 글의 연결이 그대로다
  근거: `bakerydemo/blog/models.py:42`, `:74`
- [ ] 보낸 문의 기록(FormSubmission)이 그대로다. 지금 1건이다
  근거: DB
- [ ] Site 레코드(`127.0.0.1:8000`, 기본 사이트)가 그대로다. API 절대 URL이 여기에 기댄다
  근거: DB

---

## 결정 — 모두 지금 동작대로 유지 (2026-12-09)

버그처럼 보이는 동작도 이번 업그레이드에서는 고치지 않는다. 고치는 일은 업그레이드가 끝난 뒤 따로 한다.

| ⚠️ | 현재 동작 | 결정 |
|----|-----------|------|
| 블로그 태그 화면 순서 | 날짜순이 아닌 트리 순서 | ☑ 유지 |
| 매장 영업 상태 | 화·목 항상 closed, `closed` 무시, 시간대 없는 `datetime.now()` | ☑ 유지 |
| 문의 폼 오류 표시 | `subject` 오류만 보인다 | ☑ 유지 |
| 검색 결과 라벨 · 순서 | "Bread"에 콜론 없음, 관련도가 아닌 트리 순서 | ☑ 유지 |
| 검색 결과 페이지 이동 | 링크가 없다 | ☑ 유지 |
| Elasticsearch 검색 범위 · 라벨 | 모든 타입을 검색하고 나머지는 "Bread" | ☑ 유지 |
| 빵 목록 페이지 링크 | `?page=&page=2` 형식 | ☑ 유지 |
| 빵 목록 페이지 이동 영역 | 1쪽뿐이어도 보인다 | ☑ 유지 |
| 홈 추천 구역 1 개수 | 도움말은 3개, 실제로는 4개 | ☑ 유지 |
| 홈 프로모 문구 | `richtext` 대신 `\|safe`라 내부 링크가 변환되지 않는다 | ☑ 유지 |
| 갤러리 이미지 순서 | 정한 기준이 없다 → 지금 순서를 기록해 고정 | ☑ 유지 |
