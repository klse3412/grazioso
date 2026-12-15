"""공통 헬퍼 — 기능 테스트가 함께 쓰는 데이터 만들기 · 시각 고정 · 화면에서 값 꺼내기 · 기대값 비교.

지키는 것은 「옳은 동작」이 아니라 「지금(2022년 판) 동작」이다. 기대값은 원본이 실제로 낸 출력이다
(`tests/expected/<이름>.json`, 올리는 중에는 고치지 않는다). CLAUDE.md 8절 「테스트 표준」을 따른다.

기대값은 legacy-start에서 한 번만 수집했다. 실행할 때는 비교만 한다.
"""
import contextlib
import io
import json
import os
import re
import shutil
import tempfile
from datetime import datetime as real_datetime
from unittest import mock

from bs4 import BeautifulSoup
from django.contrib.staticfiles import finders
from django.core.management import call_command
from django.test import TestCase, override_settings

EXPECTED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'expected')

# 영업시간 확인용 고정 주(2019-03-04 월 ~ 03-10 일). 시각에 따라 바뀌는 값은 이 주로 고정한다.
WEEKDAY_DATES = {
    'MON': (2019, 3, 4), 'TUE': (2019, 3, 5), 'WED': (2019, 3, 6), 'THU': (2019, 3, 7),
    'FRI': (2019, 3, 8), 'SAT': (2019, 3, 9), 'SUN': (2019, 3, 10),
}


def norm(text):
    """공백·줄바꿈을 한 칸으로 모은다(화면에 보이는 글자만 비교하려고)."""
    return ' '.join((text or '').split())


@contextlib.contextmanager
def frozen_now(weekday, hhmm):
    """`LocationPage.is_open()`이 쓰는 현재 시각을 고정한다. weekday는 MON..SUN, hhmm은 '10:00'."""
    hour, minute = (int(x) for x in hhmm.split(':'))
    fixed = real_datetime(*WEEKDAY_DATES[weekday], hour, minute)

    class FrozenDatetime(real_datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed

    with mock.patch('bakerydemo.locations.models.datetime', FrozenDatetime):
        yield


@contextlib.contextmanager
def stub_embeds():
    """임베드 블록이 바깥 사이트에 접속하지 않게 고정 HTML을 돌려준다(원본도 접속이 필요한 부분)."""
    class Embed:
        html = '<iframe src="https://embed.example.test/video"></iframe>'

    with mock.patch('wagtail.embeds.embeds.get_embed', lambda *a, **k: Embed()):
        yield


def load_example_data():
    """원본 서버와 같은 예제 데이터(`load_initial_data`)를 테스트 DB에 넣는다."""
    with contextlib.redirect_stdout(io.StringIO()):
        call_command('load_initial_data')


@override_settings(ALLOWED_HOSTS=['testserver', '127.0.0.1'], ROOT_URLCONF='tests.urls')
class BakeryTestCase(TestCase):
    """예제 데이터가 든 테스트 DB + 클래스마다 새 임시 미디어 폴더. 원본 DB·미디어는 건드리지 않는다."""

    expected_name = None  # tests/expected/<expected_name>.json
    _expected_cache = {}

    @classmethod
    def setUpClass(cls):
        cls._media_dir = tempfile.mkdtemp(prefix='bakery-media-')
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_dir)
        cls._media_override.enable()
        try:
            super().setUpClass()
        except BaseException:
            cls._media_override.disable()
            shutil.rmtree(cls._media_dir, ignore_errors=True)
            raise

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media_dir, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        load_example_data()

    # ---- 기대값 -------------------------------------------------------
    def expected(self, feature):
        path = os.path.join(EXPECTED_DIR, '%s.json' % self.expected_name)
        if path not in self._expected_cache:
            with open(path, encoding='utf-8') as f:
                self._expected_cache[path] = json.load(f)
        return self._expected_cache[path].get(feature, {})

    def setUp(self):
        super().setUp()
        self.observed = {}

    def tearDown(self):
        # 화면에서 항목이 통째로 사라져 비교 반복문을 건너뛰어도 잡는다.
        self.assertEqual(len(self.observed), 1, self.id())
        for feature, seen in self.observed.items():
            self.assertSetEqual(seen, set(self.expected(feature)), feature)
        super().tearDown()

    def observe(self, feature, case, actual):
        """원본에서 관찰한 값과 비교한다."""
        actual = json.loads(json.dumps(actual, ensure_ascii=False))
        with self.subTest(feature=feature, case=case):
            seen = self.observed.setdefault(feature, set())
            self.assertNotIn(case, seen)
            seen.add(case)
            expected = self.expected(feature)
            self.assertIn(case, expected, '기대값에 없는 케이스: %s / %s' % (feature, case))
            self.assertEqual(expected[case], actual, '%s / %s' % (feature, case))

    # ---- 요청 ---------------------------------------------------------
    def get(self, path, **kwargs):
        return self.client.get(path, **kwargs)

    def soup(self, response):
        return BeautifulSoup(response.content.decode('utf-8'), 'html.parser')

    def get_soup(self, path, status=200, **kwargs):
        response = self.get(path, **kwargs)
        self.assertEqual(response.status_code, status, '%s → %s' % (path, response.status_code))
        return self.soup(response)

    # ---- 데이터 -------------------------------------------------------
    def page(self, title, model=None):
        from wagtail.core.models import Page
        qs = (model.objects if model else Page.objects).filter(title=title)
        return qs.get().specific if model is None else qs.get()

    def url(self, title, model=None):
        return self.page(title, model).url


# ---- 경계 데이터 만들기(예제 데이터에 없는 경우를 테스트 DB에만 더한다) --------------
def make_blog(title, introduction='', date=None, live=True):
    from django.utils.text import slugify
    from bakerydemo.blog.models import BlogIndexPage, BlogPage
    page = BlogPage(title=title, slug=slugify(title), introduction=introduction, date_published=date, live=live)
    BlogIndexPage.objects.get().add_child(instance=page)
    return page


def make_bread(title, first_published, origin=None, bread_type=None):
    """빵 한 개를 더한다. 목록 순서(최초 게시일 내림차순)가 정해지도록 게시일을 직접 정한다."""
    from django.utils.text import slugify
    from wagtail.core.models import Page
    from bakerydemo.breads.models import BreadPage, BreadsIndexPage
    page = BreadPage(title=title, slug=slugify(title), introduction='', origin=origin, bread_type=bread_type)
    BreadsIndexPage.objects.get().add_child(instance=page)
    Page.objects.filter(pk=page.pk).update(first_published_at=first_published)
    return page


# ---- 화면에서 값 꺼내기(글자 · 순서 · 링크만) -------------------------------
def top_menu(soup):
    nav = soup.find(id='main-navigation')
    return [
        {'text': norm(li.get_text()), 'href': li.a.get('href'), 'active': 'active' in (li.get('class') or [])}
        for li in nav.find_all('li', recursive=True)
    ]


def breadcrumb(soup):
    ol = soup.select_one('nav.breadcrumb-container ol.breadcrumb')
    if ol is None:
        return []
    return [{'text': norm(li.get_text()), 'href': (li.a.get('href') if li.a else None)} for li in ol.find_all('li')]


def footer_copyright(soup):
    el = soup.select_one('footer .copyright')
    return norm(el.get_text()) if el else None


def heading(soup, level='h1'):
    el = soup.find('main').find(level) if soup.find('main') else None
    return norm(el.get_text()) if el else None


def links_in(el):
    return [{'text': norm(a.get_text()), 'href': a.get('href')} for a in el.find_all('a')] if el else []


def page_title(soup):
    return norm(soup.title.get_text()) if soup.title else None


def meta_description(soup):
    el = soup.find('meta', attrs={'name': 'description'})
    return el.get('content') if el else None


def static_files_exist(soup):
    """화면이 가리키는 정적 파일(CSS · JS)이 정적 파일 찾기 장치에서 찾아지는지(주소 → 찾음 여부)."""
    from django.conf import settings
    result = []
    refs = [l.get('href') for l in soup.find_all('link', rel='stylesheet')]
    refs += [s.get('src') for s in soup.find_all('script') if s.get('src')]
    for ref in refs:
        if ref and ref.startswith(settings.STATIC_URL):
            result.append({'src': ref, 'found': bool(finders.find(ref[len(settings.STATIC_URL):]))})
        else:
            result.append({'src': ref, 'found': None})
    return result


def media_image_size(url):
    """화면 이미지 주소가 가리키는 파일을 열어 (폭, 높이)를 돌려준다. 파일이 없으면 None."""
    from django.conf import settings
    from PIL import Image
    if not url or not url.startswith(settings.MEDIA_URL):
        return None
    path = os.path.join(settings.MEDIA_ROOT, url[len(settings.MEDIA_URL):])
    if not os.path.exists(path):
        return None
    with Image.open(path) as img:
        return [img.width, img.height]


def words(root, selector):
    return [norm(node.get_text(' ')) for node in root.select(selector)]


def content(main):
    return {
        'text': norm(main.get_text(' ')),
        'links': links_in(main),
        'images': [bool(img.get('src')) for img in main.find_all('img')],
        'headings': words(main, 'h1,h2,h3,h4'),
    }


def background_url(main):
    match = re.search(r"""background-image:\s*url\(['"]?([^'")]+)""", str(main))
    return match.group(1) if match else None


def background(main):
    return media_image_size(background_url(main))
