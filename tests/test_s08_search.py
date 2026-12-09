"""keep.md §8 검색 /search/?q="""
from unittest import skip

from .support import BakeryTestCase, links, model, region, text

WORDS = ["bread", "yeast", "london"]


def results(s):
    """결과 한 줄 = [라벨과 제목이 함께 보이는 글, 링크]"""
    main = region(s, "main")
    out = []
    for h4 in main.find_all("h4"):
        a = h4.find("a")
        out.append([text(h4), a.get("href") if a else None])
    return out


class SearchTests(BakeryTestCase):
    section = "s08_search"

    def search(self, query):
        return self.soup("/search/" + query)

    def add_breads(self, n):
        """'bread' 결과가 10개를 넘도록 빵을 n개 더한다(예제 데이터만으로는 6개)."""
        BreadPage = model("breads.BreadPage")
        index = model("breads.BreadsIndexPage").objects.get()
        for i in range(n):
            index.add_child(instance=BreadPage(title=f"Test bread {i + 1}", slug=f"test-bread-{i + 1}"))

    # keep.md:137 맞는 블로그 글 · 빵 · 매장이 나온다
    def test_s8_01_types(self):
        out = {}
        for w in WORDS + ["reykjavik", "anpan"]:
            labels = [r[0].split(" ")[0] for r in results(self.search(f"?q={w}&page=1"))]
            out[w] = sorted(set(labels))
        self.expect("s8_01", out)

    # keep.md:138 같은 검색어(bread, yeast, london)로 나오는 결과 집합
    def test_s8_02_result_sets(self):
        out = {}
        for w in WORDS:
            pages = [results(self.search(f"?q={w}&page={p}")) for p in (1, 2, 3)]
            out[w] = sorted({tuple(r) for page in pages for r in page})
        self.expect("s8_02", out)

    # keep.md:139 브라우저 탭 제목: 결과가 없으면 "Search", 있으면 "Search results"
    def test_s8_03_tab_title(self):
        self.expect("s8_03", {q: text(self.search(q).find("title")) for q in ["?q=bread", "?q=zzzz", ""]})

    # keep.md:141 결과 위에 "You searched for “검색어”"
    def test_s8_04_you_searched(self):
        self.expect("s8_04", {q: text(region(self.search(q), "main").find("p"))
                              for q in ["?q=bread", "?q=yeast", "?q=zzzz"]})

    # ⚠️ 원본 버그 유지 — keep.md:143 라벨 "Blog post:", "Location:", "Bread"(콜론 없음), 링크, search_description
    def test_s8_05_bug_labels(self):
        out = {}
        for w in WORDS:
            s = self.search(f"?q={w}")
            out[w] = [text(li) for li in region(s, "main").find_all("li")]
        self.expect("s8_05", out)

    # keep.md:144 한 페이지에 10개, 잘못된 page 값은 1페이지, 범위를 넘으면 마지막 페이지 (결과 16개로)
    def test_s8_06_ten_per_page(self):
        self.add_breads(10)
        out = {}
        for q in ["?q=bread", "?q=bread&page=1", "?q=bread&page=2", "?q=bread&page=abc", "?q=bread&page=99"]:
            r = results(self.search(q))
            out[q] = {"count": len(r), "first": r[0][0] if r else None}
        self.expect("s8_06", out)

    # ⚠️ 원본 버그 유지 — keep.md:145 결과 화면에 페이지 이동 링크가 없다, ?page=2 를 직접 넣어야 보인다
    def test_s8_07_bug_no_page_links(self):
        self.add_breads(10)
        main = region(self.search("?q=bread"), "main")
        self.expect("s8_07", {
            "page_links": [l for l in links(main) if "page" in (l[1] or "")],
            "page_2": [r[0] for r in results(self.search("?q=bread&page=2"))],
        })

    # keep.md:147 검색어가 없으면 "You didn't search for anything!", 결과가 없으면 "No results found"
    def test_s8_08_empty_and_none(self):
        self.expect("s8_08", {q: text(region(self.search(q), "main")) for q in ["", "?q=", "?q=zzzz"]})

    # ⚠️ 원본 버그 유지 — keep.md:148 결과 순서는 관련도가 아니라 트리 순서
    def test_s8_09_bug_tree_order(self):
        out = {}
        for w in WORDS:
            out[w] = [r[1] for p in (1, 2, 3) for r in results(self.search(f"?q={w}&page={p}"))]
        self.expect("s8_09", out)

    # ⚠️ 원본 버그 유지 — keep.md:149 production 에서 ELASTICSEARCH_ENDPOINT 가 있으면 모든 페이지 타입 + "Bread" 라벨
    @skip("건너뜀: Elasticsearch 서버와 production 패키지(elasticsearch 등)가 원본 .venv 에 없다")
    def test_s8_10_bug_elasticsearch_all_types(self):
        pass

    # keep.md:151 검색어 조회수 기록 — 검색할 때마다 그 검색어의 조회수가 1 늘어난다
    def test_s8_11_query_hits(self):
        Query = model("wagtailsearchpromotions.Query|wagtailsearch.Query")

        def hits(word):
            q = Query.objects.filter(query_string=word).first()
            return q.hits if q else 0

        before = hits("bread")
        self.search("?q=bread")
        self.search("?q=Bread")
        self.expect("s8_11", {"before": before, "after_two_searches": hits("bread"),
                              "stored_queries": sorted(Query.objects.values_list("query_string", flat=True))})
