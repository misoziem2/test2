"""keep.md §1 공통 (모든 화면)"""
from pathlib import Path

from django.contrib.staticfiles import finders

from .support import BakeryTestCase, links, model, norm, region, soup, text

SCREENS = ["/", "/breads/", "/breads/anpan/", "/locations/", "/blog/", "/blog/wild-yeast/",
           "/gallery/", "/contact-us/", "/about/", "/search/?q=bread"]


def static_text(url):
    """페이지가 불러오는 정적 파일의 내용(파일을 찾지 못하면 None)."""
    from django.conf import settings
    if not url or not url.startswith(settings.STATIC_URL):
        return None
    path = finders.find(url[len(settings.STATIC_URL):].split("?")[0])
    return Path(path).read_text(encoding="utf-8", errors="replace") if path else None


class CommonTests(BakeryTestCase):
    section = "s01_common"

    # keep.md:32 왼쪽 위 "The Wagtail Bakery" 로고를 누르면 / (홈)로 간다
    def test_s1_01_logo_links_home(self):
        out = {}
        for path in SCREENS:
            banner = region(self.soup(path), "banner")
            out[path] = [l for l in links(banner) if l[0] == "The Wagtail Bakery"]
        self.expect("s1_01", out)

    # keep.md:33 위 메뉴: live이면서 "메뉴에 표시"가 켜진 페이지, 지금 순서
    def test_s1_02_top_menu(self):
        out = {path: links(region(self.soup(path), "nav")) for path in SCREENS}
        self.expect("s1_02", out)

    # keep.md:34 하위 항목이 있으면 드롭다운, 지금 있는 구역은 active로 강조
    def test_s1_03_dropdown_and_active(self):
        out = {}
        for path in SCREENS:
            nav = region(self.soup(path), "nav")
            out[path] = {
                "active": [text(li.find("a")) for li in nav.find_all("li") if "active" in (li.get("class") or [])],
                "dropdowns": [[text(li.find("a")), links(li.find("ul"))] for li in nav.find_all("li")
                              if li.find("ul")],
            }
        self.expect("s1_03", out)

    # keep.md:35 좁은 화면에서는 ☰ 단추로 메뉴가 펼쳐지고 접힌다 (JS 실행은 확인 못 함: 단추 · 대상 · 스크립트만)
    def test_s1_04_mobile_menu_button(self):
        s = self.soup("/")
        button = region(s, "banner").find("button")
        target = button.get("data-target", "") if button else ""
        nav = s.select_one(target) if target.startswith("#") else None
        scripts = [sc.get("src") for sc in s.find_all("script") if sc.get("src")]
        self.expect("s1_04", {
            "button": [button.get("aria-label"), text(button)] if button else None,
            "opens_menu_links": links(nav),
            "scripts": [[src, static_text(src) is not None,
                         "collapse" in (static_text(src) or "")] for src in scripts],
        })

    # keep.md:36 헤더 검색창 → /search 로 GET → /search/ 로 넘어가며 q 유지
    def test_s1_05_header_search(self):
        form = region(self.soup("/"), "banner").find("form")
        field = form.find("input", attrs={"type": "text"})
        resp = self.client.get(form.get("action"), {field.get("name"): "bread"}, follow=True)
        self.expect("s1_05", {
            "form": [form.get("action"), (form.get("method") or "").lower(), field.get("name"),
                     field.get("placeholder")],
            "redirects": [[u, c] for u, c in resp.redirect_chain],
            "final_heading": text(soup(resp).find("h1")),
            "searched": text(soup(resp).find("main").find("p")),
        })

    # keep.md:37 브레드크럼: 2단계 아래에서는 🏠 > 상위 > 현재, 홈과 1단계에서는 없음
    def test_s1_06_breadcrumbs(self):
        out = {}
        for path in ["/", "/breads/", "/breads/anpan/", "/blog/wild-yeast/", "/locations/", "/about/"]:
            crumb = region(self.soup(path), "breadcrumb")
            ol = crumb.find("ol") if crumb else None
            out[path] = {"text": text(ol), "links": links(ol)}
        self.expect("s1_06", out)

    # keep.md:38 푸터: GitHub · Twitter · wagtail.org 링크와 FooterText, 아이콘 글꼴 CSS
    def test_s1_07_footer(self):
        s = self.soup("/")
        footer = region(s, "footer")
        css = "".join(static_text(l.get("href")) or "" for l in s.find_all("link", rel="stylesheet"))
        self.expect("s1_07", {
            "links": [[l[1]] for l in links(footer)],
            "text": text(footer),
            "icon_css": {name: name in css for name in [".fa-github", ".fa-twitter", ".fa-link", ".fa-home",
                                                        ".fa-circle"]},
        })

    # keep.md:39 <title> 은 "Wagtail demo bakery " + seo_title 또는 제목, meta description 은 search_description
    def test_s1_08_title_and_description(self):
        out = {}
        for path in SCREENS:
            s = self.soup(path)
            desc = s.find("meta", attrs={"name": "description"})
            out[path] = [text(s.find("title")), desc.get("content") if desc else None]
        self.expect("s1_08", out)

    # keep.md:40 메시지 영역: 블로그 태그 화면이 띄우는 알림이 다음 화면에 한 번 나온다
    def test_s1_09_message_once(self):
        first = self.client.get("/blog/tags/xxx/", follow=True)
        second = self.client.get("/blog/")
        self.expect("s1_09", {
            "redirects": [[u, c] for u, c in first.redirect_chain],
            "first": text(region(soup(first), "messages")),
            "second": text(region(soup(second), "messages")),
        })

    # keep.md:41 초안 페이지는 메뉴 · 목록 · 홈 추천 구역 · 검색 어디에도 나오지 않는다
    def test_s1_10_drafts_hidden(self):
        Page = model("wagtailcore.Page")
        for slug in ["about", "anpan", "wild-yeast"]:
            Page.objects.get(slug=slug).specific.unpublish()
        out = {
            "menu": links(region(self.soup("/"), "nav")),
            "home": [l[0] for l in links(region(self.soup("/"), "main"))],
            "breads": [l[0] for l in links(region(self.soup("/breads/"), "main"))],
            "blog": [l[0] for l in links(region(self.soup("/blog/"), "main"))],
            "search_anpan": text(region(self.soup("/search/?q=anpan"), "main")),
            "search_yeast": text(region(self.soup("/search/?q=yeast"), "main")),
            "about_status": self.page("/about/").status_code,
        }
        self.expect("s1_10", out)

    # keep.md:43 편집자로 로그인하면 모든 공개 화면에 Wagtail 유저바가 뜬다
    def test_s1_11_userbar_for_editor(self):
        anonymous = {p: [l for l in links(self.soup(p)) if (l[1] or "").startswith("/admin/")] for p in SCREENS}
        self.client.force_login(model("auth.User").objects.get(username="admin"))
        editor = {}
        for p in SCREENS:
            s = self.soup(p)
            editor[p] = sorted({norm(l[0]) for l in links(s) if (l[1] or "").startswith("/admin/")})
        self.expect("s1_11", {"anonymous": anonymous, "editor": editor})

    # keep.md:45 <body> class 가 template-<페이지 타입> 이다
    def test_s1_12_body_class(self):
        out = {p: self.soup(p).find("body").get("class") for p in SCREENS + ["/locations/reykjavik/"]}
        self.expect("s1_12", out)
