"""keep.md §3 블로그 /blog/"""
from .support import BakeryTestCase, bg_sizes, img_sizes, links, model, region, soup, text

POSTS = ["wild-yeast", "bread-circuses", "icelandic-baking", "joy-baking-soda", "sliced-bread",
         "desserts-benefits"]


def post_cards(main):
    """글 카드 = 글 상세로 가는 링크. [보이는 글, 주소, 이미지 크기]"""
    out = []
    for a in main.find_all("a"):
        href = a.get("href") or ""
        if href.startswith("/blog/") and "/tags/" not in href and href != "/blog/":
            out.append([text(a), href, img_sizes(a)])
    return out


def tag_links(main):
    return [l for l in links(main) if "/tags/" in (l[1] or "")]


class BlogTests(BakeryTestCase):
    section = "s03_blog"

    # keep.md:64 글 목록 위에 블로그 페이지 제목과 소개 문구
    def test_s3_01_heading(self):
        main = region(self.soup("/blog/"), "main")
        self.expect("s3_01", {"h1": text(main.find("h1")), "intro": text(main.find("h1").find_next("p"))})

    # keep.md:66 글 목록은 date_published 최신순
    def test_s3_02_list_order(self):
        main = region(self.soup("/blog/"), "main")
        self.expect("s3_02", [c[0] for c in post_cards(main)])

    # keep.md:67 카드: 이미지(850×450), 제목, 소개 15단어, "날짜 by 저자1, 저자2"
    def test_s3_03_cards(self):
        main = region(self.soup("/blog/"), "main")
        self.expect("s3_03", post_cards(main))

    # keep.md:68 위쪽 태그 목록: 모든 글의 태그를 중복 없이 이름순
    def test_s3_04_tag_list(self):
        main = region(self.soup("/blog/"), "main")
        self.expect("s3_04", tag_links(main))

    # keep.md:69 태그를 누르면 /blog/tags/<slug>/, 그 태그의 글만, "Viewing all blog posts by <태그>"
    def test_s3_05_tag_page(self):
        out = {}
        for name, href in tag_links(region(self.soup("/blog/"), "main")):
            resp = self.client.get(href, follow=True)
            main = region(soup(resp), "main")
            out[href] = {"redirects": [[u, c] for u, c in resp.redirect_chain],
                         "posts": [c[1] for c in post_cards(main)],
                         "viewing": text(main.find("span", class_="outline").find_parent("p"))}
        self.expect("s3_05", out)

    # ⚠️ 원본 버그 유지 — keep.md:70 태그 화면의 글 순서는 날짜순이 아니라 트리 순서 (yeast)
    def test_s3_06_bug_tag_page_tree_order(self):
        main = region(self.soup("/blog/tags/yeast/"), "main")
        self.expect("s3_06", [c[0] for c in post_cards(main)])

    # keep.md:71 없는 태그(/blog/tags/xxx/)는 블로그 목록으로 돌아가고 알림이 뜬다
    def test_s3_07_unknown_tag(self):
        resp = self.client.get("/blog/tags/xxx/", follow=True)
        self.expect("s3_07", {"redirects": [[u, c] for u, c in resp.redirect_chain],
                              "message": text(region(soup(resp), "messages"))})

    # keep.md:72 /blog/tags/ 는 알림 없이 블로그 목록으로 돌아간다
    def test_s3_08_tags_root(self):
        resp = self.client.get("/blog/tags/", follow=True)
        self.expect("s3_08", {"redirects": [[u, c] for u, c in resp.redirect_chain],
                              "message": text(region(soup(resp), "messages"))})

    # keep.md:73 태그는 있지만 글이 없으면 "Oh, snap. ..." 문구
    def test_s3_09_tag_without_posts(self):
        Tag = model("taggit.Tag")
        used = set(model("blog.BlogPageTag").objects.values_list("tag_id", flat=True))
        unused = Tag.objects.exclude(id__in=used).order_by("slug").first()
        main = region(self.soup(f"/blog/tags/{unused.slug}/"), "main")
        self.expect("s3_09", {"tag": unused.slug, "posts": post_cards(main),
                              "text": text(main.find(class_="blog-list"))})

    # keep.md:74 글 상세: 히어로, 소개, 저자 아바타(50×50)와 이름, 게시일, 본문, "Tagged with:" 태그 버튼
    def test_s3_10_post_detail(self):
        out = {}
        for slug in POSTS:
            s = self.soup(f"/blog/{slug}/")
            main = region(s, "main")
            out[slug] = {"text": text(main), "links": links(main), "hero": bg_sizes(main),
                         "images": img_sizes(main)}
        self.expect("s3_10", out)
