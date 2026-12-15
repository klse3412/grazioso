from bakerydemo.base.models import GalleryPage
from tests.helpers import BakeryTestCase, media_image_size, norm


class GalleryTests(BakeryTestCase):
    expected_name = 'gallery'

    # 기능: 갤러리에 선택한 컬렉션의 이미지가 썸네일과 제목으로 나온다 · F-GALLERY-001 · T-GALLERY-001-FUNC-001
    def test_collection_thumbnails(self):
        page = GalleryPage.objects.get()
        for collection in [page.collection, None]:
            page.collection = collection
            page.save()
            main = self.get_soup('/gallery/').main
            self.observe('F-GALLERY-001', str(collection), [
                [norm(fig.get_text()), media_image_size(fig.img['src'])] for fig in main.find_all('figure')
            ])
