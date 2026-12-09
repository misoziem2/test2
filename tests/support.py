"""기능 중심 테스트의 공용 도구.

- 정답은 2022년 원본(태그 legacy-start, .venv)이 실제로 낸 출력이다: tests/expected/<절>.json
- 테스트는 사용자가 보는 글 · 순서 · 링크 · 이미지 크기만 읽는다. HTML 세부와 화면 뒤 부품은 보지 않는다.
- 기대값 기록은 tests/capture_expected.py 만 한다. 테스트 코드는 기대값 파일을 쓰지 않는다.
"""
import contextlib
import datetime as _dt
import io
import json
import re
import shutil
import tempfile
from pathlib import Path
from unittest import mock

from bs4 import BeautifulSoup
from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

EXPECTED_DIR = Path(__file__).resolve().parent / "expected"

# capture_expected.py 가 기록할 때만 dict 로 바뀐다. 평소(manage.py test)에는 None — 비교만 한다.
RECORDING = None

# 시각 고정: 2026-12-07 월요일 10:00
FIXED_NOW = _dt.datetime(2026, 12, 7, 10, 0, 0)


def frozen_datetime(fixed):
    class FrozenDatetime(_dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed if tz is None else fixed.replace(tzinfo=tz)

    return FrozenDatetime


@contextlib.contextmanager
def freeze(fixed):
    """매장 영업 상태(is_open)는 서버 시각을 읽는다. 그 시각만 고정한다."""
    with mock.patch("bakerydemo.locations.models.datetime", frozen_datetime(fixed)):
        yield


def model(label):
    """앱 이름이 바뀐 모델도 찾는다(예: 검색 조회수 Query). label = 'app.Model' 또는 'a.M|b.M'."""
    for one in label.split("|"):
        try:
            return apps.get_model(one)
        except LookupError:
            continue
    raise LookupError(label)


# ---------------------------------------------------------------- 화면에서 읽기

def norm(s):
    return " ".join((s or "").split())


def soup(resp):
    return BeautifulSoup(resp.content.decode("utf-8"), "html.parser")


def text(node):
    if node is None:
        return None
    node = BeautifulSoup(str(node), "html.parser")
    for t in node(["script", "style", "noscript", "template"]):
        t.decompose()
    return norm(node.get_text(" "))


def links(node):
    if node is None:
        return []
    return [[text(a), a.get("href")] for a in node.find_all("a")]


def media_size(url):
    """화면에 나온 이미지 주소의 실제 픽셀 크기 [가로, 세로]. 파일 이름은 판마다 달라도 된다."""
    from PIL import Image as PILImage

    if not url:
        return None
    if url.startswith(settings.MEDIA_URL):
        path = Path(settings.MEDIA_ROOT) / url[len(settings.MEDIA_URL):]
        if not path.exists():
            return "파일 없음"
        with PILImage.open(path) as im:
            return [im.width, im.height]
    return "media 밖: " + url


def img_sizes(node):
    if node is None:
        return []
    return [media_size(img.get("src")) for img in node.find_all("img")]


def bg_sizes(node):
    if node is None:
        return []
    out = []
    nodes = ([node] if node.get("style") else []) + node.find_all(style=True)
    for el in nodes:
        m = re.search(r"url\('?([^')]+)'?\)", el["style"])
        if m:
            out.append(media_size(m.group(1)))
    return out


def main(s):
    return s.find("main")


def region(s, name):
    finders = {
        "banner": lambda: s.find(attrs={"role": "banner"}),
        "nav": lambda: s.find("nav", attrs={"aria-label": "Primary site navigation"}),
        "breadcrumb": lambda: s.find("nav", attrs={"aria-label": "breadcrumb"}),
        "main": lambda: s.find("main"),
        "footer": lambda: s.find("footer"),
        "messages": lambda: s.find(class_="messages"),
    }
    return finders[name]()


# ---------------------------------------------------------------- 기대값 비교

def _plain(value):
    return json.loads(json.dumps(value, ensure_ascii=False, default=str))


_cache = {}


def expected(section):
    if section not in _cache:
        path = EXPECTED_DIR / f"{section}.json"
        _cache[section] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    return _cache[section]


def expect(tc, section, key, observed):
    observed = _plain(observed)
    if RECORDING is not None:
        RECORDING.setdefault(section, {})[key] = observed
        return
    data = expected(section)
    if key not in data:
        tc.fail(f"기대값이 없다: tests/expected/{section}.json 의 {key}")
    tc.assertEqual(observed, data[key], f"원본 출력과 다르다: {section}.json / {key}")


# ---------------------------------------------------------------- 예제 데이터

class BakeryTestCase(TestCase):
    """테스트 DB에 원본 서버와 같은 예제 데이터를 넣는다(load_initial_data). media는 임시 폴더에 둔다."""

    section = None

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.mkdtemp(prefix="bakery-media-")
        cls._media_override = override_settings(MEDIA_ROOT=cls._media)
        cls._media_override.enable()
        cls._freeze = freeze(FIXED_NOW)
        cls._freeze.__enter__()
        try:
            super().setUpClass()
        except Exception:
            cls._freeze.__exit__(None, None, None)
            cls._media_override.disable()
            shutil.rmtree(cls._media, ignore_errors=True)
            raise

    @classmethod
    def tearDownClass(cls):
        try:
            super().tearDownClass()
        finally:
            cls._freeze.__exit__(None, None, None)
            cls._media_override.disable()
            shutil.rmtree(cls._media, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            call_command("load_initial_data")

    def expect(self, key, observed):
        expect(self, self.section, key, observed)

    def page(self, path, **kw):
        return self.client.get(path, **kw)

    def soup(self, path, **kw):
        return soup(self.page(path, **kw))
