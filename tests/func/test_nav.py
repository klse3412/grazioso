"""NAV: 메뉴 · 로고 · 빵 부스러기 · 푸터 · 404 · 푸터 아이콘."""
import posixpath
import re

from django.conf import settings
from django.contrib.staticfiles import finders

from tests.helpers import BakeryTestCase, breadcrumb, footer_copyright, norm, page_title, top_menu

MENU_LINKS = ['/breads/', '/locations/', '/blog/', '/gallery/', '/contact-us/', '/about/']
ICON_CLASSES = ['fa-github', 'fa-twitter', 'fa-link']
FONT_EXTENSIONS = ('.eot', '.woff', '.woff2', '.ttf', '.svg', '.otf')


def icon_css_report(soup):
    """푸터 아이콘을 그리는 CSS가 아이콘 규칙과 글꼴 파일을 모두 갖췄는지(파일 이름이 아니라 결과만)."""
    rules = dict.fromkeys(ICON_CLASSES, False)
    fonts_found = []
    for link in soup.find_all('link', rel='stylesheet'):
        href = link.get('href') or ''
        if not href.startswith(settings.STATIC_URL):
            continue
        rel = href[len(settings.STATIC_URL):]
        path = finders.find(rel)
        if not path:
            continue
        with open(path, encoding='utf-8', errors='ignore') as f:
            css = f.read()
        defined_here = [c for c in ICON_CLASSES if '.%s' % c in css]
        for c in defined_here:
            rules[c] = True
        if defined_here:
            for ref in re.findall(r'url\(([^)]+)\)', css):
                ref = ref.strip('\'" ').split('?')[0].split('#')[0]
                if ref.lower().endswith(FONT_EXTENSIONS):
                    font_rel = posixpath.normpath(posixpath.join(posixpath.dirname(rel), ref))
                    fonts_found.append(bool(finders.find(font_rel)))
    return {'아이콘 규칙': rules, '글꼴 파일을 모두 찾음': bool(fonts_found) and all(fonts_found)}


class NavTests(BakeryTestCase):
    expected_name = 'nav'

    # 기능: 위 메뉴가 사이트 루트의 「메뉴에 표시」 자식 페이지를 순서대로 보여 준다 · F-NAV-001 · T-NAV-001-FUNC-001
    def test_top_menu_items_and_links(self):
        # Given: 예제 데이터
        # When: 홈을 열고 메뉴 링크를 하나씩 연다
        soup = self.get_soup('/')
        menu = top_menu(soup)
        # Then: 메뉴 6개가 순서대로 · 링크가 모두 열린다 · 홈에서 모든 화면에 갈 수 있다
        self.observe('F-NAV-001', '홈: 메뉴 항목(이름 · 주소 · 순서)', menu)
        for href in MENU_LINKS:
            self.observe('F-NAV-001', '메뉴 링크 요청: ' + href, self.get(href).status_code)
        self.observe('F-NAV-001', '홈에서 갈 수 있는 화면(메뉴 주소)', sorted(m['href'] for m in menu))

    # 기능: 지금 보는 섹션의 메뉴 항목에 활성 표시가 붙는다 · F-NAV-002 · T-NAV-002-FUNC-001
    def test_current_section_menu_is_active(self):
        # Given/When/Then: 섹션을 열면 그 항목만 활성
        for path in ['/breads/', '/blog/']:
            menu = top_menu(self.get_soup(path))
            self.observe('F-NAV-002', path + ' 요청 → 활성 항목', [m['text'] for m in menu if m['active']])

    # 기능: 좁은 화면에서 ☰ 단추를 누르면 메뉴가 열린다 · F-NAV-003 · T-NAV-003-FUNC-001
    # 주의: 누르면 열리는 동작은 브라우저에서만 확인된다(사람 확인 항목). 여기서는 동작에 필요한 부품이 그대로인지만 본다.
    def test_mobile_menu_toggle_parts(self):
        # Given/When: 홈을 연다
        soup = self.get_soup('/')
        button = soup.find('button', attrs={'aria-label': 'Mobile menu'})
        nav = soup.find(id='main-navigation')
        scripts = [s['src'].rsplit('/', 1)[-1] for s in soup.body.find_all('script', src=True)]
        # Then: ☰ 단추 · 접힌 메뉴 · 여는 스크립트가 있다
        self.observe('F-NAV-003', '☰ 단추와 접히는 메뉴', {
            '단추 있음': button is not None,
            '단추가 여는 메뉴': button.get('data-target') if button else None,
            '단추 동작 방식': button.get('data-toggle') if button else None,
            '메뉴가 처음에 접힘': 'collapse' in (nav.get('class') or []) if nav else None,
            '메뉴 항목 수': len(nav.find_all('li')) if nav else None,
        })
        self.observe('F-NAV-003', '메뉴를 여는 스크립트', scripts)

    # 기능: 로고를 누르면 홈으로 간다 · F-NAV-004 · T-NAV-004-FUNC-001
    def test_logo_links_home(self):
        # Given/When: 홈이 아닌 화면을 연다
        soup = self.get_soup('/breads/')
        logo = soup.select_one('a.logo')
        # Then: 로고 글자와 링크
        self.observe('F-NAV-004', '로고', {'글자': norm(logo.get_text()), '링크': logo.get('href')})

    # 기능: 홈이 아닌 페이지에는 빵 부스러기가 보이고, 홈에는 안 보인다 · F-NAV-005 · T-NAV-005-FUNC-001
    def test_breadcrumb_hidden_on_home(self):
        # Given/When/Then: 홈 · 빵 목록 · 빵 상세
        for label, path in [('홈', '/'), ('빵 목록', '/breads/'), ('빵 상세(Baguette)', self.url('Baguette'))]:
            self.observe('F-NAV-005', label, breadcrumb(self.get_soup(path)))

    # 기능: 모든 화면 아래에 푸터 문구가 보인다 · F-NAV-006 · T-NAV-006-FUNC-001
    def test_footer_text_on_every_page(self):
        # Given/When/Then: 아무 화면
        for path in ['/', '/breads/', '/blog/']:
            self.observe('F-NAV-006', path + ' 푸터 문구', footer_copyright(self.get_soup(path)))

    # 기능: 없는 주소는 404 화면이 나온다 · F-NAV-007 · T-NAV-007-FUNC-001
    # 주의: 사이트의 404 화면은 DEBUG=False에서만 나온다(테스트는 DEBUG=False로 돈다).
    def test_missing_url_shows_site_404(self):
        # Given/When: 없는 주소
        response = self.get('/nope/')
        soup = self.soup(response)
        main = soup.find('main')
        # Then: 404 · 화면 제목 · 본문 제목
        self.observe('F-NAV-007', '/nope/ 요청', {
            '상태': response.status_code,
            '화면 제목': page_title(soup),
            '본문 제목': [norm(h.get_text()) for h in main.find_all(['h1', 'h2'])] if main else None,
        })

    # 기능: 푸터에 아이콘 링크 3개가 보인다 · F-NAV-008 · T-NAV-008-FUNC-001
    def test_footer_icon_links(self):
        # Given/When: 홈을 연다
        soup = self.get_soup('/')
        footer = soup.select_one('footer')
        # Then: 링크 3개 · 아이콘 3개 · 아이콘 CSS와 글꼴 파일이 있다
        links = []
        for a in footer.select('ul.list-inline a'):
            icon = [c for c in a.find_all('i')[-1].get('class', []) if c in ICON_CLASSES]
            links.append({'링크': a.get('href'), '아이콘': icon})
        self.observe('F-NAV-008', '푸터 링크와 아이콘', links)
        self.observe('F-NAV-008', '아이콘 CSS와 글꼴', icon_css_report(soup))
