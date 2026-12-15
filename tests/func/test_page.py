import json
from io import BytesIO

from PIL import Image
from wagtail.images import get_image_model

from tests.helpers import (BakeryTestCase, background_url, content, media_image_size,
                           meta_description, norm, stub_embeds, words)


class PageTests(BakeryTestCase):
    expected_name = 'page'

    # 기능: 일반 페이지와 본문 블록(제목·문단·인용·이미지·임베드)이 그려진다 · F-PAGE-001 · T-PAGE-001-FUNC-001
    def test_about(self):
        self.observe('F-PAGE-001', '/about/', content(self.get_soup('/about/').main))

    # 기능: 본문 블록 5종이 각각 그려진다 (F-PAGE-001을 블록별로 나눈 것) · F-PAGE-002 · T-PAGE-002-FUNC-001
    def test_blocks(self):
        page = self.page('About')
        image = get_image_model().objects.get(pk=40)
        blocks = [('heading_block', {'size': size, 'heading_text': 'Heading'})
                  for size in ['h2', 'h3', 'h4', '']]
        blocks += [
            ('image_block', {'image': image.pk, 'caption': 'Loaf', 'attribution': 'Lee'}),
            ('block_quote', {'text': 'Fresh bread', 'attribute_name': 'Baker'}),
            ('embed_block', 'https://embed.example.test/video'),
            ('paragraph_block', '<p>Enjoy <strong>bread</strong></p>'),
        ]
        with stub_embeds():
            for kind, value in blocks:
                page.body = json.dumps([{'type': kind, 'value': value}])
                page.save()
                main = self.get_soup('/about/').main
                label = kind + (' ' + value['size'] if kind == 'heading_block' else '')
                self.observe('F-PAGE-002', label.strip(), {
                    'text': norm(main.get_text(' ')),
                    'headings': [(h.name, norm(h.text)) for h in main.select('h2,h3,h4')],
                    'images': [media_image_size(i['src']) for i in main.select('figure img')],
                    'embed': [i['src'] for i in main.select('iframe')],
                    'emphasis': words(main, 'strong,b'), 'quote': words(main, 'blockquote'),
                })

    # 기능: 화면 제목(`<title>`)과 설명(`description`)이 정해진 꼴이다 · F-PAGE-003 · T-PAGE-003-FUNC-001
    def test_title_and_description(self):
        for path in ['/', '/about/', '/blog/', '/search/', '/search/?q=bread', '/nope/']:
            soup = self.get_soup(path, status=404 if path == '/nope/' else 200)
            self.observe('F-PAGE-003', path, [soup.title.text, meta_description(soup)])
        page = self.page('About')
        page.seo_title, page.search_description = 'Our bakery', 'Bread and more'
        page.save()
        soup = self.get_soup('/about/')
        self.observe('F-PAGE-003', 'SEO', [soup.title.text, meta_description(soup)])

    def asset(self, url):
        response = self.get(url)
        data = b''.join(response.streaming_content) if response.streaming else response.content
        return [response.status_code, response['Content-Type'].split(';')[0], bool(data)], data

    # 기능: 이미지 변환(썸네일·배경)이 만들어지고 파일이 열린다 (Pillow 의존) · F-PAGE-004 · T-PAGE-004-FUNC-001
    def test_images(self):
        for path, selector in [('/', None), ('/breads/', 'img'), ('/blog/', 'img'),
                               ('/locations/', 'img'), ('/gallery/', 'figure img'),
                               (self.url('The Great Icelandic Baking Show'), '.author img')]:
            main = self.get_soup(path).main
            url = main.select_one(selector)['src'] if selector else background_url(main)
            result, data = self.asset(url)
            with Image.open(BytesIO(data)) as image:
                image.load()
                self.observe('F-PAGE-004', path, [result, image.size])

    # 기능: 화면이 쓰는 정적 파일(CSS · JS · 글꼴)이 열린다 · F-PAGE-005 · T-PAGE-005-FUNC-001
    def test_styles_and_scripts(self):
        soup = self.get_soup('/')
        for selector, attr in [('link[rel=stylesheet]', 'href'), ('script[src]', 'src')]:
            self.observe('F-PAGE-005', attr, [self.asset(node[attr])[0] for node in soup.select(selector)])
