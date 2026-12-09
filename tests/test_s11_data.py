"""keep.md §11 데이터 — 테스트 DB 에 넣은 예제 데이터(원본 서버와 같은 load_initial_data)"""
from pathlib import Path

from django.conf import settings

from .support import BakeryTestCase, model


class DataTests(BakeryTestCase):
    section = "s11_data"

    # keep.md:225 페이지 수 30개(API total_count), 트리 경로
    def test_s11_01_pages(self):
        Page = model("wagtailcore.Page")
        self.expect("s11_01", {
            "api_total_count": self.client.get("/api/v2/pages/").json()["meta"]["total_count"],
            "url_paths": list(Page.objects.order_by("path").values_list("url_path", flat=True)),
        })

    # keep.md:226 이미지 37개, 원본 파일이 그대로 열린다
    def test_s11_02_images(self):
        from PIL import Image as PILImage

        out = []
        for image in model("wagtailimages.Image").objects.order_by("id"):
            path = Path(settings.MEDIA_ROOT) / image.file.name
            size = None
            if path.exists():
                with PILImage.open(path) as im:
                    size = [im.width, im.height]
            out.append([image.id, image.title, image.file.name, size])
        self.expect("s11_02", out)

    # keep.md:227 문서 수 0개
    def test_s11_03_documents(self):
        self.expect("s11_03", model("wagtaildocs.Document").objects.count())

    # keep.md:228 스니펫: People, FooterText, Country, BreadType, BreadIngredient
    def test_s11_04_snippets(self):
        self.expect("s11_04", {
            "people": [[p.first_name, p.last_name, p.job_title] for p in model("base.People").objects.order_by("id")],
            "footer": [f.body for f in model("base.FooterText").objects.order_by("id")],
            "countries": list(model("breads.Country").objects.order_by("id").values_list("title", flat=True)),
            "bread_types": list(model("breads.BreadType").objects.order_by("id").values_list("title", flat=True)),
            "ingredients": list(model("breads.BreadIngredient").objects.order_by("id").values_list("name", flat=True)),
        })

    # keep.md:230 블로그 태그 8개와 글의 연결
    def test_s11_05_blog_tags(self):
        rows = model("blog.BlogPageTag").objects.values_list("content_object__slug", "tag__name")
        out = {}
        for slug, tag in rows:
            out.setdefault(slug, []).append(tag)
        self.expect("s11_05", {"posts": {k: sorted(v) for k, v in sorted(out.items())},
                               "distinct_tags": sorted({t for _, t in rows})})

    # keep.md:232 보낸 문의 기록(FormSubmission) 1건
    def test_s11_06_form_submissions(self):
        out = []
        for sub in model("wagtailforms.FormSubmission").objects.order_by("id"):
            data = sub.get_data() if hasattr(sub, "get_data") else sub.form_data
            out.append({k: v for k, v in sorted(dict(data).items()) if k != "submit_time"})
        self.expect("s11_06", out)

    # keep.md:234 Site 레코드(127.0.0.1:8000, 기본 사이트)
    def test_s11_07_site(self):
        self.expect("s11_07", [[s.hostname, s.port, s.is_default_site, s.root_page.url_path]
                               for s in model("wagtailcore.Site").objects.order_by("id")])
