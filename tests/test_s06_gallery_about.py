"""keep.md §6 갤러리 /gallery/ · 소개 /about/"""
from .support import BakeryTestCase, bg_sizes, img_sizes, region, text


def gallery_items(main):
    return [[text(fig.find("figcaption")), img_sizes(fig)] for fig in main.find_all("figure")]


class GalleryAboutTests(BakeryTestCase):
    section = "s06_gallery_about"

    # keep.md:111 갤러리: 히어로, 소개, 컬렉션 이미지(285×200)와 이미지 제목 캡션
    def test_s6_01_gallery(self):
        main = region(self.soup("/gallery/"), "main")
        self.expect("s6_01", {"text": text(main), "hero": bg_sizes(main), "items": gallery_items(main)})

    # ⚠️ 원본 버그 유지 — keep.md:112 갤러리 이미지 순서를 정하는 코드가 없다 → 지금 순서를 고정
    def test_s6_02_bug_gallery_order(self):
        main = region(self.soup("/gallery/"), "main")
        self.expect("s6_02", [item[0] for item in gallery_items(main)])

    # keep.md:114 소개(StandardPage): 이미지(폭 500), 제목, 본문
    def test_s6_03_about(self):
        main = region(self.soup("/about/"), "main")
        self.expect("s6_03", {"text": text(main), "images": img_sizes(main)})
