from xml.etree import ElementTree

from tests.helpers import BakeryTestCase


class SitemapTests(BakeryTestCase):
    expected_name = 'sitemap'

    # 기능: `/sitemap.xml`이 공개 페이지 주소를 담아 응답한다 · F-SITEMAP-001 · T-SITEMAP-001-FUNC-001
    def test_public_urls(self):
        response = self.get('/sitemap.xml', HTTP_HOST='127.0.0.1:8000')
        xml = ElementTree.fromstring(response.content)
        self.observe('F-SITEMAP-001', '/sitemap.xml',
                     [response.status_code, response['Content-Type'], sorted(e.text for e in xml.findall('.//{*}loc'))])
