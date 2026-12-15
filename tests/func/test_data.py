"""DATA: DB에 든 데이터(페이지 · 이미지 · 그 밖의 데이터)가 그대로다.

원본 서버와 같은 예제 데이터를 테스트 DB에 넣고 개수를 센다. 원본 DB 파일 자체의 해시 비교는 기준점(P3)에서 따로 한다.
"""
from collections import Counter

from tests.helpers import BakeryTestCase


class DataTests(BakeryTestCase):
    expected_name = 'data'

    # 기능: DB의 페이지와 이미지가 그대로다 · F-DATA-001 · T-DATA-001-FUNC-001
    def test_pages_and_images_unchanged(self):
        from wagtail.core.models import Page, Collection
        from wagtail.documents.models import Document
        from wagtail.images.models import Image

        # Given: 원본 서버와 같은 예제 데이터(BakeryTestCase가 넣어 둔다)
        # When: 페이지 · 이미지 · 문서를 센다
        by_type = Counter(
            '%s.%s' % (p.content_type.app_label, p.content_type.model) for p in Page.objects.all().select_related('content_type')
        )
        bakeries = Collection.objects.get(name='Bakeries')

        # Then: 원본이 낸 개수와 같다
        self.observe('F-DATA-001', '페이지 수', {'전체': Page.objects.count(), '공개': Page.objects.live().count()})
        self.observe('F-DATA-001', '페이지 종류별 수', dict(sorted(by_type.items())))
        self.observe('F-DATA-001', '이미지 · 문서 수', {'이미지': Image.objects.count(), '문서': Document.objects.count()})
        self.observe('F-DATA-001', '컬렉션 Bakeries의 이미지 수', Image.objects.filter(collection=bakeries).count())

    # 기능: 페이지·이미지 말고 다른 DB 데이터도 그대로다 · F-DATA-002 · T-DATA-002-FUNC-001
    def test_other_data_unchanged(self):
        from taggit.models import Tag
        from wagtail.contrib.forms.models import FormSubmission
        from wagtail.core.models import Collection
        from wagtail.search.models import Query

        from bakerydemo.base.models import FooterText, People
        from bakerydemo.breads.models import BreadIngredient, BreadType, Country

        # Given: 원본 서버와 같은 예제 데이터
        # When: 각 종류의 개수를 센다
        counts = {
            'People': People.objects.count(),
            'FooterText': FooterText.objects.count(),
            'BreadType': BreadType.objects.count(),
            'Country': Country.objects.count(),
            'BreadIngredient': BreadIngredient.objects.count(),
            'Tag': Tag.objects.count(),
            'Collection': Collection.objects.count(),
            'FormSubmission': FormSubmission.objects.count(),
            'Query': Query.objects.count(),
        }

        # Then: 원본이 낸 개수와 같다(검색어 기록 3건이 그대로여야 한다)
        self.observe('F-DATA-002', '종류별 개수', counts)
        self.observe('F-DATA-002', '검색어 기록', sorted(Query.objects.values_list('query_string', flat=True)))
        self.observe('F-DATA-002', '날짜별 조회수', [
            [query.query_string, day.date.isoformat(), day.hits]
            for query in Query.objects.order_by('query_string')
            for day in query.daily_hits.order_by('date')
        ])
