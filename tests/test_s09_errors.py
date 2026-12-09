"""keep.md §9 오류 화면 등"""
import importlib

from django.template.loader import render_to_string
from django.test import override_settings
from django.urls import clear_url_caches

from .support import BakeryTestCase, bg_sizes, img_sizes, links, model, region, soup, text

PAGES = ["/", "/blog/", "/blog/wild-yeast/", "/breads/", "/breads/anpan/", "/locations/",
         "/locations/reykjavik/", "/gallery/", "/about/", "/contact-us/"]


def reload_urls():
    import bakerydemo.urls
    importlib.reload(bakerydemo.urls)
    clear_url_caches()


class ErrorTests(BakeryTestCase):
    section = "s09_errors"

    # keep.md:155 없는 주소는 404 화면이 공통 레이아웃과 "Page not found" 로
    def test_s9_01_not_found(self):
        resp = self.page("/no-such-page/")
        s = soup(resp)
        self.expect("s9_01", {"status": resp.status_code, "title": text(s.find("title")),
                              "main": text(region(s, "main")), "menu": links(region(s, "nav"))})

    # keep.md:156 500 화면은 단독 HTML (메뉴 없이 문구만)
    def test_s9_02_server_error_page(self):
        s = soup(type("R", (), {"content": render_to_string("500.html").encode()})())
        self.expect("s9_02", {"title": text(s.find("title")), "text": text(s.find("body")), "links": links(s)})

    # keep.md:157 Wagtail 리다이렉트(옛 주소 → 새 주소)
    def test_s9_03_redirects(self):
        Redirect = model("wagtailredirects.Redirect")
        Page = model("wagtailcore.Page")
        Redirect.objects.create(old_path="/old-breads", redirect_page=Page.objects.get(slug="breads"))
        Redirect.objects.create(old_path="/old-site", redirect_link="https://wagtail.org/", is_permanent=False)
        out = {}
        for path in ["/old-breads", "/old-breads/", "/old-site", "/old-site/"]:
            resp = self.page(path)
            out[path] = [resp.status_code, resp.get("Location")]
        self.expect("s9_03", out)

    # keep.md:158 이미지 rendition 이 열린다 — 파일 이름은 달라져도 되고, 크기는 같아야 한다
    def test_s9_04_renditions(self):
        out = {}
        for path in PAGES:
            main = region(self.soup(path), "main")
            out[path] = {"img": img_sizes(main), "background": bg_sizes(main)}
        self.expect("s9_04", out)

    # keep.md:159 DEBUG 일 때만 동작하는 주소 셋(favicon · /media/ · /test404/ · /test500/), production 에서는 없다
    def test_s9_05_debug_only_urls(self):
        image = model("wagtailimages.Image").objects.get(id=8)
        paths = ["/favicon.ico", "/test404/", "/test500/", "/media/" + image.file.name]

        def observe():
            out = {}
            for p in paths:
                resp = self.page(p)
                body = text(soup(resp).find("h1")) if "html" in resp.get("Content-Type", "") else None
                out[p.replace(image.file.name, "<이미지 8 원본>")] = [resp.status_code, resp.get("Location"), body]
            return out

        normal = observe()
        try:
            with override_settings(DEBUG=True):
                reload_urls()
                debug = observe()
        finally:
            reload_urls()
        self.expect("s9_05", {"DEBUG=False": normal, "DEBUG=True": debug})
