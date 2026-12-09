"""keep.md §2 홈 /"""
from .support import BakeryTestCase, bg_sizes, img_sizes, links, model, text


def h2_section(s, heading):
    """제목(h2)이 heading 인 추천 구역: 그 제목 다음에 오는 항목들."""
    h2 = next((h for h in s.find_all("h2") if text(h) == heading), None)
    return h2.find_next_sibling() if h2 else None


class HomeTests(BakeryTestCase):
    section = "s02_home"

    def home(self):
        return self.soup("/")

    # keep.md:50 히어로: 배경 이미지, 제목, hero_text, CTA 문구와 링크
    def test_s2_01_hero(self):
        s = self.home()
        hero = s.find("main").find("h1").find_parent(style=True)
        self.expect("s2_01", {"text": text(hero), "links": links(hero), "background": bg_sizes(hero)})

    # keep.md:51 프로모: 이미지(200×200), 제목, 리치텍스트
    def test_s2_02_promo(self):
        s = self.home()
        h3 = s.find("main").find("h3")
        promo = h3.find_parent("div").find_parent("div")
        self.expect("s2_02", {"text": text(promo), "images": img_sizes(promo)})

    # ⚠️ 원본 버그 유지 — keep.md:52 프로모 문구는 |safe 로 나가서 내부 페이지 링크가 바뀌지 않는다
    def test_s2_03_bug_promo_link_not_expanded(self):
        home = model("base.HomePage").objects.get()
        home.promo_text = '<p>See our <a linktype="page" id="3">Breads</a></p>'
        home.save()
        s = self.home()
        a = next(a for a in s.find("main").find_all("a") if text(a) == "Breads" and a.find_parent("p"))
        self.expect("s2_03", {"text": text(a), "href": a.get("href"), "attrs": sorted(a.attrs)})

    # ⚠️ 원본 버그 유지 — keep.md:54 추천 구역 1(Breads): 하위 페이지를 4개까지(도움말은 3개)
    def test_s2_04_bug_featured_1_shows_four(self):
        sec = h2_section(self.home(), "Breads")
        self.expect("s2_04", {"links": links(sec), "images": img_sizes(sec)})

    # keep.md:55 본문 StreamField
    def test_s2_05_body(self):
        s = self.home()
        body = s.find("main").find(class_="streamfield")
        self.expect("s2_05", {"text": text(body), "images": img_sizes(body)})

    # keep.md:56 추천 구역 2(Locations): 3개까지, 이미지 + 제목 + 소개 15단어
    def test_s2_06_featured_2(self):
        sec = h2_section(self.home(), "Locations")
        self.expect("s2_06", {"text": text(sec), "links": links(sec), "images": img_sizes(sec)})

    # keep.md:57 추천 구역 3: 6개까지, 이미지 + 제목
    def test_s2_07_featured_3(self):
        s = self.home()
        headings = [text(h) for h in s.find("main").find_all("h2")]
        sec = h2_section(s, headings[-1])
        self.expect("s2_07", {"heading": headings[-1], "links": links(sec), "images": img_sizes(sec)})

    # keep.md:58 각 구역의 하위 페이지 순서는 트리 순서다
    def test_s2_08_featured_order(self):
        s = self.home()
        out = {}
        for h in s.find("main").find_all("h2"):
            out[text(h)] = [l[0] for l in links(h.find_next_sibling()) if l[0]]
        self.expect("s2_08", out)
