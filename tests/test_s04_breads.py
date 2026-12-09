"""keep.md §4 빵 /breads/"""
import datetime

from django.utils import timezone

from .support import BakeryTestCase, img_sizes, links, model, region, text


def bread_cards(main):
    out = []
    for a in main.find_all("a"):
        href = a.get("href") or ""
        if href.startswith("/breads/") and href != "/breads/":
            out.append([text(a), href, img_sizes(a)])
    return out


def pagination(s):
    nav = s.find("nav", attrs={"aria-label": "Pagination"})
    return {"text": text(nav), "links": links(nav)} if nav else None


class BreadTests(BakeryTestCase):
    section = "s04_breads"

    def add_breads(self, n):
        """빵을 n개 더한다(가장 최근 게시 → 목록 맨 앞)."""
        BreadPage = model("breads.BreadPage")
        index = model("breads.BreadsIndexPage").objects.get()
        for i in range(n):
            page = BreadPage(title=f"Test Bread {i + 1}", slug=f"test-bread-{i + 1}",
                             first_published_at=timezone.make_aware(datetime.datetime(2030, 1, 1 + i)))
            index.add_child(instance=page)

    # keep.md:80 목록 위에 페이지 제목과 소개 문구
    def test_s4_01_heading(self):
        main = region(self.soup("/breads/"), "main")
        self.expect("s4_01", {"h1": text(main.find("h1")), "intro": text(main.find("h1").find_next("p"))})

    # keep.md:82 first_published_at 최신순, 한 페이지에 12개 (빵 13개로 12 · 1)
    def test_s4_02_order_and_twelve_per_page(self):
        before = [c[0] for c in bread_cards(region(self.soup("/breads/"), "main"))]
        self.add_breads(2)
        page1 = [c[0] for c in bread_cards(region(self.soup("/breads/"), "main"))]
        page2 = [c[0] for c in bread_cards(region(self.soup("/breads/?page=2"), "main"))]
        self.expect("s4_02", {"11_breads": before, "13_breads_page1": page1, "13_breads_page2": page2})

    # keep.md:83 카드: 이미지(180×180), 이름, Origin, Type
    def test_s4_03_cards(self):
        self.expect("s4_03", bread_cards(region(self.soup("/breads/"), "main")))

    # keep.md:84 페이지 번호 · previous · next, ?page= 가 숫자가 아니면 1페이지, 범위를 넘으면 마지막 페이지
    def test_s4_04_paging(self):
        self.add_breads(2)
        out = {}
        for q in ["", "?page=1", "?page=2", "?page=abc", "?page=99"]:
            s = self.soup("/breads/" + q)
            out[q or "(없음)"] = {"first": [c[0] for c in bread_cards(region(s, "main"))][:1],
                                  "count": len(bread_cards(region(s, "main"))),
                                  "pagination": pagination(s)}
        self.expect("s4_04", out)

    # ⚠️ 원본 버그 유지 — keep.md:85 번호 링크 형식이 ?page=&page=2 다 (그 링크를 따라가면 2쪽)
    def test_s4_05_bug_page_link_format(self):
        self.add_breads(2)
        s = self.soup("/breads/")
        hrefs = [l[1] for l in pagination(s)["links"] if l[1]]
        number_link = next(h for h in hrefs if h.endswith("page=2") and "&" in h)
        followed = [c[0] for c in bread_cards(region(self.soup("/breads/" + number_link), "main"))]
        self.expect("s4_05", {"hrefs": hrefs, "followed": followed})

    # ⚠️ 원본 버그 유지 — keep.md:86 빵이 2개 이상이면 1쪽뿐이어도 페이지 이동 영역이 나온다
    def test_s4_06_bug_pagination_with_one_page(self):
        with_11 = pagination(self.soup("/breads/"))
        Bread = model("breads.BreadPage")
        for page in Bread.objects.order_by("path")[1:]:
            page.unpublish()
        with_1 = pagination(self.soup("/breads/"))
        self.expect("s4_06", {"11_breads": with_11, "1_bread": with_1})

    # keep.md:88 빵 상세: 제목, 이미지(폭 500), 소개, 본문, Origin, Type, Ingredients
    def test_s4_07_detail(self):
        out = {}
        for href in [c[1] for c in bread_cards(region(self.soup("/breads/"), "main"))]:
            main = region(self.soup(href), "main")
            out[href] = {"text": text(main), "images": img_sizes(main)}
        self.expect("s4_07", out)

    # keep.md:89 상세 이미지가 넓은 화면에서는 오른쪽 열, 좁은 화면에서는 제목 아래
    def test_s4_08_detail_image_placement(self):
        main = region(self.soup("/breads/anpan/"), "main")
        out = []
        for fig in main.find_all("figure"):
            out.append({"classes": fig.get("class"), "after_title": fig.find_previous("h1") is not None
                        and fig.find_previous("h1").find_parent("div") == fig.find_parent("div"),
                        "size": img_sizes(fig)})
        self.expect("s4_08", out)
