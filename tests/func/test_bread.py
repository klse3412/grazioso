from datetime import datetime, timezone
from urllib.parse import urljoin

from bakerydemo.breads.models import BreadIngredient
from tests.helpers import BakeryTestCase, content, links_in, make_bread, norm, words


class BreadTests(BakeryTestCase):
    expected_name = 'bread'

    # 기능: 빵 목록이 최초 게시일 **내림차순**이다 · F-BREAD-001 · T-BREAD-001-FUNC-001
    def test_newest_first(self):
        self.observe('F-BREAD-001', '/breads/', words(self.get_soup('/breads/').main, 'h2'))

    # 기능: 목록 카드에 빵마다 사진·제목·원산지·종류가 보인다 (없는 값은 그 줄이 안 보인다) · F-BREAD-002 · T-BREAD-002-FUNC-001
    def test_origin_and_type(self):
        make_bread('Plain loaf', datetime(2020, 1, 1, tzinfo=timezone.utc))
        for card in self.get_soup('/breads/').main.find_all('a'):
            if card.h2:
                self.observe('F-BREAD-002', norm(card.h2.text),
                             [card['href'], bool(card.img and card.img.get('src')),
                              [li.get_text().strip().splitlines() for li in card.find_all('li')]])

    # 기능: 목록은 12개씩 나뉘고 페이지 이동이 동작한다 · F-BREAD-003 · T-BREAD-003-FUNC-001
    def test_pagination(self):
        for count in [11, 12, 13]:
            if count > 11:
                make_bread('Loaf %s' % count, datetime(2020, 1, count, tzinfo=timezone.utc))
            main = self.get_soup('/breads/').main
            self.observe('F-BREAD-003', str(count), [words(main, 'h2'), links_in(main.nav)])
        # Legacy number links repeat the page parameter. Follow the actual links.
        for query in dict.fromkeys(['?page=2', '?page=999', '?page=abc'] + [a['href'] for a in main.nav.select('a[href]')]):
            page = self.get_soup(urljoin('/breads/', query)).main
            self.observe('F-BREAD-003', query, [words(page, 'h2'), links_in(page.nav)])

    # 기능: 빵 화면에 제목·소개·본문·사진·원산지·종류·재료가 보인다 · F-BREAD-004 · T-BREAD-004-FUNC-001
    def test_bread_ingredients(self):
        bread = self.page('Baguette')
        self.observe('F-BREAD-004', 'Baguette', content(self.get_soup(bread.url).main))
        bread.ingredients.set(list(BreadIngredient.objects.order_by('pk')))
        bread.save()
        self.observe('F-BREAD-004', 'with ingredients', content(self.get_soup(bread.url).main))
