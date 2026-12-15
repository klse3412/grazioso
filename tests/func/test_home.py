"""HOME: 홈의 제목 · 행동 유도 문구 · 홍보 영역 · 추천 섹션."""
import re

from tests.helpers import BakeryTestCase, norm


def hero_parts(soup):
    hero = soup.select_one('.home-hero')
    bg = re.search(r"url\('(.+?)'\)", soup.select_one('.hero').get('style', ''))
    cta = hero.select_one('a.hero-cta-link')
    return hero, bg, cta


def promo_parts(soup):
    promo = soup.select_one('.promo')
    return {
        '제목': norm(promo.h3.get_text()) if promo.h3 else None,
        '문구': norm(promo.select_one('.promo-text').get_text(' ')) if promo.select_one('.promo-text') else None,
        '이미지 있음': promo.find('img') is not None,
    }


def featured_sections(soup):
    out = {}
    for name in ['feature-1', 'feature-2', 'feature-3']:
        box = soup.select_one('.' + name)
        title = box.h2
        out[name] = {
            '제목': norm(title.get_text()) if title else None,
            '항목': [norm(li.h3.get_text()) for li in box.select('.featured-children li')],
        }
    return out


class HomeTests(BakeryTestCase):
    expected_name = 'home'

    def home(self):
        from bakerydemo.base.models import HomePage
        return HomePage.objects.get()

    # 기능: 홈에 제목 · 소개 문구 · 배경 이미지가 보인다 · F-HOME-001 · T-HOME-001-FUNC-001
    def test_hero_title_intro_and_image(self):
        # Given/When: 홈을 연다
        hero, bg, _ = hero_parts(self.get_soup('/'))
        # Then: 제목 · 소개 · 배경 이미지
        self.observe('F-HOME-001', '홈 첫 화면', {
            '제목': norm(hero.h1.get_text()),
            '소개': norm(hero.select_one('p.lead').get_text()),
            '배경 이미지 있음': bg is not None,
        })

    # 기능: 행동 유도 문구(CTA)가 지정한 페이지로 이어진다 · F-HOME-002 · T-HOME-002-FUNC-001
    def test_cta_links_to_chosen_page(self):
        # Given/When: 예제 데이터 그대로
        hero, _, cta = hero_parts(self.get_soup('/'))
        self.observe('F-HOME-002', '홈: CTA 문구와 링크',
                     {'링크': cta.get('href') if cta else None, '문구': norm(cta.get_text()) if cta else None})
        # Given: CTA 링크를 비운 데이터
        home = self.home()
        text = home.hero_cta
        home.hero_cta_link = None
        home.save()
        # When/Then: 문구만 보이고 링크는 없다
        hero, _, cta = hero_parts(self.get_soup('/'))
        self.observe('F-HOME-002', 'CTA 링크를 비움', {
            '링크 있음': cta is not None,
            '문구가 보임': text in norm(hero.get_text()),
        })

    # 기능: 홍보 영역이 보인다 · F-HOME-003 · T-HOME-003-FUNC-001
    def test_promo_area(self):
        # Given/When: 예제 데이터 그대로
        self.observe('F-HOME-003', '홈: 홍보 영역', promo_parts(self.get_soup('/')))
        # Given: 홍보 이미지 · 제목 · 문구가 모두 빈 데이터
        home = self.home()
        home.promo_image = None
        home.promo_title = ''
        home.promo_text = ''
        home.save()
        # When/Then: 홍보 영역이 없다
        self.observe('F-HOME-003', '홍보 영역을 비움', promo_parts(self.get_soup('/')))

    # 기능: 추천 섹션 3개가 제목과 함께 자식 페이지를 개수 제한대로 보여 준다 · F-HOME-004 · T-HOME-004-FUNC-001
    def test_featured_sections(self):
        # Given/When: 예제 데이터 그대로(빵 11개 · 매장 6개 · 글 6개)
        sections = featured_sections(self.get_soup('/'))
        # Then: 섹션마다 제목과 항목(개수 제한: 4 · 3 · 6)
        for name in ['feature-1', 'feature-2', 'feature-3']:
            self.observe('F-HOME-004', '홈: ' + name, sections[name])
        # Given: 각 섹션을 하나씩 비운다.
        home = self.home()
        for number in (1, 2, 3):
            field = 'featured_section_%s' % number
            original = getattr(home, field)
            setattr(home, field, None)
            home.save()
            self.observe('F-HOME-004', '섹션 %s을 비움' % number, featured_sections(self.get_soup('/')))
            setattr(home, field, original)
