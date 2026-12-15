import re
from urllib.parse import parse_qs, urlsplit

from tests.helpers import BakeryTestCase, frozen_now, links_in, media_image_size, norm, words


class LocationTests(BakeryTestCase):
    expected_name = 'loc'

    # 기능: 매장 목록이 제목 가나다(알파벳)순이다 · F-LOC-001 · T-LOC-001-FUNC-001
    def test_alphabetical(self):
        self.observe('F-LOC-001', '/locations/', words(self.get_soup('/locations/').main, 'a h1'))

    # 기능: 매장 화면에 지금 영업 중이면 「This location is currently open」, 아니면 「Sorry, this location is currently closed」가 뜬다 (현재 시각 기준, 시간대 처리 없음) · F-LOC-002 · T-LOC-002-FUNC-001
    def test_opening_boundaries(self):
        # Legacy TUE/THU do not match TUES/THUR in the fixture.
        cases = [('Reykjavik', 'MON', t) for t in ['08:59', '09:00', '10:00', '18:00', '18:01']]
        cases += [('Reykjavik', d, '10:00') for d in ['TUE', 'WED', 'THU', 'FRI']]
        cases += [('Reykjavik', 'SUN', '12:00'), ('Selfoss', 'TUE', '12:00')]
        for name, day, time in cases:
            with frozen_now(day, time):
                main = self.get_soup(self.url(name)).main
                self.observe('F-LOC-002', ' '.join([name, day, time]), norm(main.p.text))

    # 기능: 요일별 영업시간이 보이고 휴무일은 「Closed」로 보인다 · F-LOC-003 · T-LOC-003-FUNC-001
    def test_hours(self):
        for city in ['Reykjavik', 'Vik']:
            self.observe('F-LOC-003', city, words(self.get_soup(self.url(city)).main, 'time'))

    # 기능: 주소와 지도(위도·경도·지도 키)가 보인다 · F-LOC-004 · T-LOC-004-FUNC-001
    def test_address_and_map(self):
        for city in ['Reykjavik', 'Akranes']:
            main = self.get_soup(self.url(city)).main
            script = main.find('script', src=re.compile('maps.googleapis'))
            key = parse_qs(urlsplit(script['src']).query).get('key')
            self.observe('F-LOC-004', city, {
                'address': list(main.address.stripped_strings),
                'coordinates': re.findall(r'(lat|lng)\s*:\s*(-?[\d.]+)', str(main)),
                'map': bool(main.find(id='map')), 'key present': bool(key),
            })

    # 기능: 매장 목록 카드에 사진·이름·주소·Map 링크가 보인다 · F-LOC-005 · T-LOC-005-FUNC-001
    def test_location_cards(self):
        for card in self.get_soup('/locations/').main.select('.location-list-item'):
            self.observe('F-LOC-005', norm(card.h1.text),
                         [links_in(card), norm(card.address.text), media_image_size(card.img['src'])])
