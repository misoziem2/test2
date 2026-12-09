"""keep.md §10 외부 연동 API 와 그 밖의 외부 접점"""
import re
from unittest import skip
from urllib.parse import urlsplit

from django.core.files.base import ContentFile
from django.test import override_settings

from .support import BakeryTestCase, model, region, text


class ApiTests(BakeryTestCase):
    section = "s10_api"

    def json(self, path, **kw):
        resp = self.client.get(path, **kw)
        return resp.json()

    def all_items(self, endpoint):
        """한 번에 20개까지라서 나눠 받는다."""
        items, offset = [], 0
        while True:
            data = self.json(f"/api/v2/{endpoint}/?limit=20&offset={offset}")
            items += data["items"]
            offset += 20
            if offset >= data["meta"]["total_count"]:
                return {"meta": data["meta"], "items": items}

    def all_pages(self):
        return self.all_items("pages")

    # keep.md:176 최상위 구조 {"meta": {"total_count": 30}, "items": [...]}
    def test_s10_01_top_level(self):
        data = self.json("/api/v2/pages/")
        self.expect("s10_01", {"keys": sorted(data), "meta": data["meta"], "items_on_first_page": len(data["items"])})

    # keep.md:177 항목 하나: id, title, meta.{type, detail_url, html_url, slug, first_published_at, locale}
    def test_s10_02_item_fields(self):
        items = self.all_pages()["items"]
        self.expect("s10_02", sorted({(tuple(sorted(i)), tuple(sorted(i["meta"]))) for i in items}))

    # keep.md:178 type 값은 app.Model 형식
    def test_s10_03_types(self):
        self.expect("s10_03", [[i["id"], i["meta"]["type"]] for i in self.all_pages()["items"]])

    # keep.md:179 detail_url 과 html_url 은 절대 URL
    def test_s10_04_absolute_urls(self):
        self.expect("s10_04", [[i["id"], i["meta"]["detail_url"], i["meta"]["html_url"]]
                               for i in self.all_pages()["items"]])

    # keep.md:180 절대 URL 의 호스트는 요청 주소가 아니라 Wagtail Site 레코드에서 온다
    def test_s10_05_host_from_site(self):
        with override_settings(ALLOWED_HOSTS=["*"]):
            other = self.json("/api/v2/pages/3/", HTTP_HOST="example.org")
        normal = self.json("/api/v2/pages/3/")
        hosts = lambda d: sorted({urlsplit(u).netloc for u in [d["meta"]["detail_url"], d["meta"]["html_url"],
                                                               d["meta"]["parent"]["meta"]["detail_url"],
                                                               d["meta"]["parent"]["meta"]["html_url"]]})
        self.expect("s10_05", {"testserver": hosts(normal), "example.org": hosts(other)})

    # keep.md:182 first_published_at 형식과 locale
    def test_s10_06_dates_and_locale(self):
        self.expect("s10_06", [[i["id"], i["meta"]["first_published_at"], i["meta"]["locale"]]
                               for i in self.all_pages()["items"]])

    # keep.md:183 초안이나 비공개 페이지는 API 목록에서 빠진다
    def test_s10_07_drafts_excluded(self):
        model("wagtailcore.Page").objects.get(slug="anpan").specific.unpublish()
        data = self.all_pages()
        detail = self.client.get("/api/v2/pages/%d/" % model("wagtailcore.Page").objects.get(slug="anpan").id)
        self.expect("s10_07", {"total_count": data["meta"]["total_count"],
                               "anpan_listed": any(i["meta"]["slug"] == "anpan" for i in data["items"]),
                               "anpan_detail_status": detail.status_code})

    # keep.md:185 쿼리 파라미터 limit, offset, type, fields=*, child_of, order, search
    def test_s10_08_query_params(self):
        out = {}
        for q in ["?limit=2", "?limit=2&offset=2", "?type=blog.BlogPage", "?type=blog.BlogPage&fields=*",
                  "?child_of=3", "?order=-title&limit=5", "?search=bread"]:
            data = self.json("/api/v2/pages/" + q)
            out[q] = {"total_count": data["meta"]["total_count"],
                      "items": [[i["id"], i.get("title")] for i in data["items"]]}
        self.expect("s10_08", out)

    # keep.md:186 fields=-title 처럼 필드를 빼는 형식
    def test_s10_09_fields_minus(self):
        data = self.json("/api/v2/pages/?limit=1&fields=-title")
        self.expect("s10_09", data["items"][0])

    # keep.md:188 다국어 필터 locale=, translation_of=
    def test_s10_10_locale_filters(self):
        out = {}
        for q in ["?locale=en", "?locale=de", "?locale=ar", "?translation_of=3", "?translation_of=3&locale=en"]:
            resp = self.client.get("/api/v2/pages/" + q)
            body = resp.json()
            out[q] = {"status": resp.status_code,
                      "total_count": body.get("meta", {}).get("total_count"),
                      "message": body.get("message")}
        self.expect("s10_10", out)

    # keep.md:190 fields=* 를 줘도 추가 필드가 없다 (타입마다)
    def test_s10_11_no_extra_fields(self):
        out = {}
        for i in self.all_pages()["items"]:
            t = i["meta"]["type"]
            if t not in out:
                item = self.json(f"/api/v2/pages/?type={t}&fields=*&limit=1")["items"][0]
                out[t] = {"keys": sorted(item), "meta": sorted(item["meta"])}
        self.expect("s10_11", out)

    # keep.md:194 상세: meta 에 show_in_menus, seo_title, search_description, alias_of, parent
    def test_s10_12_detail(self):
        out = {}
        for page_id in [i["id"] for i in self.all_pages()["items"]]:
            out[str(page_id)] = self.json(f"/api/v2/pages/{page_id}/")
        self.expect("s10_12", out)

    # keep.md:198 /api/v2/pages/find/?html_path=/breads/ → 302 로 /api/v2/pages/3/
    def test_s10_13_find(self):
        out = {}
        for path in ["/breads/", "/blog/wild-yeast/", "/no-such/"]:
            resp = self.client.get("/api/v2/pages/find/", {"html_path": path})
            out[path] = [resp.status_code, resp.get("Location")]
        self.expect("s10_13", out)

    # keep.md:203 /api/v2/images/: id, title, meta.{type, detail_url, tags, download_url}, 37개
    def test_s10_14_images(self):
        self.expect("s10_14", {"first_page": self.json("/api/v2/images/"), "all": self.all_items("images")})

    # keep.md:204 /api/v2/images/<id>/ 상세에는 width, height (id 8 → 300 × 282)
    def test_s10_15_image_detail(self):
        first = str(self.json("/api/v2/images/?limit=1")["items"][0]["id"])
        self.expect("s10_15", {i: self.json(f"/api/v2/images/{i}/") for i in ["8", first, "999"]})

    # keep.md:206 /api/v2/documents/: 같은 구조, 지금 0개
    def test_s10_16_documents(self):
        self.expect("s10_16", self.json("/api/v2/documents/"))

    # keep.md:210 /sitemap.xml: 공개 페이지 URL 이 모두 들어 있다
    def test_s10_17_sitemap(self):
        resp = self.client.get("/sitemap.xml")
        locs = re.findall(r"<loc>([^<]+)</loc>", resp.content.decode())
        lastmods = re.findall(r"<lastmod>([^<]+)</lastmod>", resp.content.decode())
        self.expect("s10_17", {"status": resp.status_code, "locs": locs, "lastmod_count": len(lastmods)})

    # keep.md:211 /documents/<id>/<파일명>: 문서 다운로드 (문서 1개를 올려서)
    def test_s10_18_document_download(self):
        Document = model("wagtaildocs.Document")
        doc = Document(title="Menu")
        doc.file.save("menu.txt", ContentFile(b"Rye bread on Mondays\n"), save=False)
        doc.save()
        url = doc.url
        resp = self.client.get(url)
        body = b"".join(resp.streaming_content) if resp.streaming else resp.content
        self.expect("s10_18", {"url_shape": re.sub(r"/\d+/", "/<id>/", url), "status": resp.status_code,
                               "body": body.decode(), "disposition": resp.get("Content-Disposition"),
                               "api_count": self.json("/api/v2/documents/")["meta"]["total_count"]})

    # keep.md:212 Google Maps JS API 호출과 callback=initMap
    def test_s10_19_google_maps_script(self):
        s = self.soup("/locations/reykjavik/")
        srcs = [sc.get("src") for sc in s.find_all("script") if "maps.googleapis.com" in (sc.get("src") or "")]
        self.expect("s10_19", srcs)

    # keep.md:213 본문의 embed 블록이 표시된다 (embed 1개를 네트워크 없이 넣어서)
    def test_s10_20_embed_block(self):
        from wagtail.embeds import embeds

        url = "https://www.youtube.com/watch?v=SGJFWirQ3ks"
        embeds.get_embed(url, finder=lambda u, max_width=None, max_height=None: {
            "title": "Bakery video", "author_name": "", "provider_name": "YouTube", "type": "video",
            "thumbnail_url": "", "width": 480, "height": 270,
            "html": '<iframe src="https://www.youtube.com/embed/SGJFWirQ3ks" title="Bakery video"></iframe>'})
        about = model("base.StandardPage").objects.get(slug="about")
        block = about.body.stream_block.child_blocks["embed_block"]
        about.body.append(("embed_block", block.to_python(url)))
        about.save()
        main = region(self.soup("/about/"), "main")
        self.expect("s10_20", [[f.get("src"), f.get("title")] for f in main.find_all("iframe")])

    # keep.md:214 production: S3 · GCS 버킷이면 이미지와 문서가 버킷에 저장된다
    @skip("건너뜀: 원본 .venv 에 production 패키지(dj-database-url · django-storages · boto3 등)가 없어 production 설정을 불러올 수 없다")
    def test_s10_21_production_storage(self):
        pass

    # keep.md:216 production: DJANGO_SECURE_SSL_REDIRECT=on 이면 https 로 넘어간다
    @skip("건너뜀: 원본 .venv 에 production 패키지가 없어 production 설정을 불러올 수 없다")
    def test_s10_22_production_ssl_redirect(self):
        pass

    # keep.md:218 production: whitenoise 가 정적 파일을 압축하고 해시 이름으로 내보낸다
    @skip("건너뜀: 원본 .venv 에 production 패키지(whitenoise)가 없다")
    def test_s10_23_production_static(self):
        pass
