"""keep.md §5 매장 /locations/"""
import datetime
import re

from .support import BakeryTestCase, bg_sizes, freeze, img_sizes, links, model, region, text

# 시각 고정 값 — 월 10:00(기본), 화 10:00, 목 10:00, 일 10:00, 일 23:00
TIMES = {
    "mon_10": datetime.datetime(2026, 12, 7, 10, 0),
    "tue_10": datetime.datetime(2026, 12, 8, 10, 0),
    "thu_10": datetime.datetime(2026, 12, 10, 10, 0),
    "sun_10": datetime.datetime(2026, 12, 13, 10, 0),
    "sun_23": datetime.datetime(2026, 12, 13, 23, 0),
}


def location_links(main):
    return [l[1] for l in links(main) if (l[1] or "").startswith("/locations/") and l[1] != "/locations/"]


class LocationTests(BakeryTestCase):
    section = "s05_locations"

    def details(self):
        return list(dict.fromkeys(location_links(region(self.soup("/locations/"), "main"))))

    def status(self, href):
        return text(region(self.soup(href), "main").find("h1").find_next("p"))

    # keep.md:96 목록 위에 페이지 제목과 소개 문구
    def test_s5_01_heading(self):
        main = region(self.soup("/locations/"), "main")
        self.expect("s5_01", {"h1": text(main.find("h1")), "intro": text(main.find("h1").find_next("p"))})

    # keep.md:98 제목 알파벳순, 이미지(660×270), 이름, 주소, "Map" 버튼
    def test_s5_02_list(self):
        main = region(self.soup("/locations/"), "main")
        self.expect("s5_02", {"text": text(main), "links": links(main), "images": img_sizes(main)})

    # keep.md:99 상세: 히어로 이미지와 제목, 영업 상태 문구 (월 10:00 · 일 23:00)
    def test_s5_03_hero_and_status(self):
        out = {}
        for href in self.details():
            main = region(self.soup(href), "main")
            hero = main.find("h1").find_parent(style=True)
            out[href] = {"title": text(main.find("h1")), "background": bg_sizes(hero),
                         "status_mon_10": self.status(href)}
            with freeze(TIMES["sun_23"]):
                out[href]["status_sun_23"] = self.status(href)
        self.expect("s5_03", out)

    # keep.md:100 Opening hours: 요일 코드와 "여는 시각 - 닫는 시각", closed 인 날은 "Closed"
    def test_s5_04_opening_hours(self):
        out = {}
        for href in self.details():
            main = region(self.soup(href), "main")
            box = next((h.find_parent("div") for h in main.find_all("h3") if text(h) == "Opening hours"), None)
            out[href] = [text(t) for t in box.find_all("time")] if box else None
        self.expect("s5_04", out)

    # keep.md:101 영업시간 각 줄의 기계가 읽는 값 <time itemprop="openingHours" datetime="...">
    def test_s5_05_opening_hours_datetime(self):
        out = {}
        for href in self.details():
            main = region(self.soup(href), "main")
            out[href] = [[t.get("itemprop"), t.get("datetime")] for t in main.find_all("time")]
        self.expect("s5_05", out)

    # keep.md:103 주소(줄바꿈 유지), 본문, Google 지도(위도 · 경도 중심, 마커, 줌 15)
    def test_s5_06_address_body_map(self):
        out = {}
        for href in self.details():
            s = self.soup(href)
            address = s.find("address")
            script = " ".join(sc.string or "" for sc in s.find_all("script") if "google.maps" in (sc.string or ""))
            out[href] = {
                "address_lines": [line for line in address.get_text("\n").split("\n") if line.strip()],
                "body": text(region(s, "main").find(class_="location-body")),
                "map": {
                    "lat": re.findall(r"lat:\s*([-\d.]+)", script),
                    "lng": re.findall(r"lng:\s*([-\d.]+)", script),
                    "zoom": re.findall(r"zoom:\s*(\d+)", script),
                    "marker_title": re.findall(r"title:\s*'([^']*)'", script),
                    "map_box": s.find(id="map") is not None,
                },
            }
        self.expect("s5_06", out)

    # ⚠️ 원본 버그 유지 — keep.md:104 is_open: 화 · 목 항상 closed, closed 체크 무시, 시간대 없는 now()
    def test_s5_07_bug_is_open(self):
        out = {}
        for name, when in TIMES.items():
            with freeze(when):
                out[name] = {href: self.status(href) for href in self.details()}
        Hours = model("locations.LocationOperatingHours")
        vik = Hours.objects.get(location__title="Vik", day="MON")
        vik.closed = True
        vik.save()
        vik_href = next(h for h in self.details() if text(self.soup(h).find("main").find("h1")) == "Vik")
        out["mon_10_vik_closed_checked"] = {vik_href: self.status(vik_href),
                                            "hours": [text(t) for t in region(self.soup(vik_href), "main").find_all("time")][:1]}
        self.expect("s5_07", out)
