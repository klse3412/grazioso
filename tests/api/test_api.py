from tests.helpers import BakeryTestCase


class ApiTests(BakeryTestCase):
    expected_name = 'api'

    def check_endpoint(self, feature, path):
        response = self.get('/api/v2/' + path, HTTP_HOST='127.0.0.1:8000')
        value = {'status': response.status_code, 'location': response.get('Location')}
        if response.content:
            value['body'] = response.json()
        self.observe(feature, path, value)
        return value.get('body')

    # 기능: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 · F-API-001 · T-API-001-INT-001
    def test_page_list(self):
        self.check_endpoint('F-API-001', 'pages/')

    # 기능: `/api/v2/pages/<id>/` 상세 응답이 그대로다 · F-API-002 · T-API-002-INT-001
    def test_page_details(self):
        for pk in [60, 999999]:
            self.check_endpoint('F-API-002', 'pages/%s/' % pk)

    # 기능: `/api/v2/pages/`의 필터가 그대로 동작한다 · F-API-003 · T-API-003-INT-001
    def test_filters(self):
        for query in ['?type=blog.BlogPage&limit=2', '?type=breads.BreadPage', '?fields=origin',
                      '?order=-id&limit=3', '?search=bread', '?child_of=60', '?slug=home',
                      'find/?html_path=/breads/']:
            self.check_endpoint('F-API-003', 'pages/' + query)

    # 기능: `/api/v2/images/` · `/api/v2/documents/` 응답이 그대로다 · F-API-004 · T-API-004-INT-001
    def test_images_and_documents(self):
        images = self.check_endpoint('F-API-004', 'images/')
        self.check_endpoint('F-API-004', 'documents/')
        for pk in [images['items'][0]['id'], 999999]:
            self.check_endpoint('F-API-004', 'images/%s/' % pk)
