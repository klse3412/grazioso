from urllib.parse import urlencode

from wagtail.search.models import Query

from tests.helpers import BakeryTestCase, content, make_blog


class SearchTests(BakeryTestCase):
    expected_name = 'search'

    # 기능: 검색어를 넣으면 맞는 글·빵·매장이 나오고 「You searched for “…”」가 보인다 · F-SEARCH-001 · T-SEARCH-001-FUNC-001
    def test_results(self):
        for q in ['bread', 'sourdough', 'Iceland', 'baguette']:
            main = self.get_soup('/search/', data={'q': q}).main
            self.observe('F-SEARCH-001', q, content(main))
        bread = self.page('Baguette')
        bread.search_description = 'Fresh from our oven'
        bread.save()
        self.observe('F-SEARCH-001', 'with description',
                     content(self.get_soup('/search/?q=baguette').main))

    # 기능: 결과가 없으면 「No results found」가 뜬다 · F-SEARCH-002 · T-SEARCH-002-FUNC-001
    def test_no_matches(self):
        self.observe('F-SEARCH-002', 'zzzzqq', content(self.get_soup('/search/?q=zzzzqq').main))

    # 기능: 검색어가 비어 있으면 결과 없이 빈 검색 화면이 나온다 · F-SEARCH-003 · T-SEARCH-003-FUNC-001
    def test_no_query(self):
        self.observe('F-SEARCH-003', '/search/', content(self.get_soup('/search/').main))

    # 기능: 결과가 10개씩 나뉘고 잘못된 페이지 번호가 처리된다 · F-SEARCH-004 · T-SEARCH-004-FUNC-001
    def test_pagination(self):
        for n in range(1, 12):
            make_blog('Batchloaf %02d' % n)
            if n >= 10:
                for page in (['1', '2'] if n == 10 else ['1', '2', '999', 'abc']):
                    main = self.get_soup('/search/', data={'q': 'Batchloaf', 'page': page}).main
                    self.observe('F-SEARCH-004', '%s page=%s' % (n, page), content(main))

    # 기능: 위쪽 검색창에서 보내면 검색 화면으로 간다 · F-SEARCH-005 · T-SEARCH-005-FUNC-001
    def test_header_form(self):
        form = self.get_soup('/').find('form', role='search')
        url = form['action'] + '?' + urlencode({form.input['name']: 'bread'})
        self.observe('F-SEARCH-005', 'bread', [form['method'].lower(), url,
                                               content(self.get_soup(url, follow=True).main)])

    # 기능: 검색하면 검색어가 기록된다 (화면에 안 보이는 결과) · F-SEARCH-006 · T-SEARCH-006-FUNC-001
    def test_hit_count(self):
        def hits():
            return {q.query_string: q.hits for q in Query.objects.all()}

        for url in ['/search/?q=bread', '/search/']:
            before = hits()
            self.get_soup(url)
            after = hits()
            self.observe('F-SEARCH-006', url, {
                key: after.get(key, 0) - before.get(key, 0)
                for key in before.keys() | after.keys() if before.get(key) != after.get(key)
            })
