from django.contrib.messages import get_messages

from bakerydemo.blog.models import BlogPage
from tests.helpers import BakeryTestCase, background, content, links_in, norm, words

ARTICLE = 'The Great Icelandic Baking Show'


class BlogTests(BakeryTestCase):
    expected_name = 'blog'

    def titles(self, path='/blog/'):
        return words(self.get_soup(path).main, 'h2')

    # 기능: 글 목록이 게시일 **내림차순**이다 · F-BLOG-001 · T-BLOG-001-FUNC-001
    def test_publication_order(self):
        main = self.get_soup('/blog/').main
        self.observe('F-BLOG-001', '/blog/', [words(main, 'h2'), words(main, '.footer')])

    # 기능: 목록 카드에 제목·소개(15단어까지 줄임)·게시일·저자가 보인다 · F-BLOG-002 · T-BLOG-002-FUNC-001
    def test_card_details(self):
        for card in self.get_soup('/blog/').main.find_all('a'):
            if card.h2:
                self.observe('F-BLOG-002', norm(card.h2.text),
                             [card.get('href'), norm(card.get_text(' ')), bool(card.img.get('src'))])

    # 기능: 목록 위에 태그 목록(글에 쓰인 태그, 중복 없이 정렬)이 보인다 · F-BLOG-003 · T-BLOG-003-FUNC-001
    def test_tag_links(self):
        self.observe('F-BLOG-003', '/blog/', links_in(self.get_soup('/blog/').main.ul))

    # 기능: 태그를 누르면 그 태그의 글만 남고 「Viewing all blog posts by …」 문구가 뜬다 · F-BLOG-004 · T-BLOG-004-FUNC-001
    def test_tag_results(self):
        # Original tag order follows the tree, unlike the index.
        for tag in ['yeast', 'dessert']:
            main = self.get_soup('/blog/tags/%s/' % tag).main
            self.observe('F-BLOG-004', tag, [words(main, 'h2'), content(main)])

    def redirect_result(self, path):
        response = self.get(path)
        return [response.status_code, response.get('Location'),
                [str(m) for m in get_messages(response.wsgi_request)]]

    # 기능: 없는 태그 주소로 가면 안내 메시지와 함께 블로그 목록으로 돌아온다 · F-BLOG-005 · T-BLOG-005-FUNC-001
    def test_unknown_tag(self):
        self.observe('F-BLOG-005', 'zzz', self.redirect_result('/blog/tags/zzz/'))

    # 기능: 글이 하나도 없으면 안내 문구가 뜬다 · F-BLOG-006 · T-BLOG-006-FUNC-001
    def test_empty_index(self):
        BlogPage.objects.update(live=False)
        self.observe('F-BLOG-006', '0 posts', content(self.get_soup('/blog/').main))

    # 기능: 글 화면에 제목·소개·저자(사진+이름)·게시일·본문·태그 링크가 보인다 · F-BLOG-007 · T-BLOG-007-FUNC-001
    def test_article(self):
        main = self.get_soup(self.url(ARTICLE)).main
        self.observe('F-BLOG-007', ARTICLE, [content(main), words(main, '.author'),
                                            [bool(a.img and a.img.get('src')) for a in main.select('.author')]])

    # 기능: 공개 상태가 아닌 글은 목록과 태그 화면에 나오지 않는다 · F-BLOG-008 · T-BLOG-008-FUNC-001
    def test_unpublished_in_lists(self):
        BlogPage.objects.filter(title='Tracking Wild Yeast').update(live=False)
        for path in ['/blog/', '/blog/tags/yeast/']:
            self.observe('F-BLOG-008', path, self.titles(path))

    # 기능: 글 화면에 부제와 큰 사진이 보이고, 사진이 없으면 사진 없이 제목만 보인다 · F-BLOG-009 · T-BLOG-009-FUNC-001
    def test_article_header(self):
        post = self.page(ARTICLE)
        for image, subtitle in [(post.image, 'Bakery news'), (None, 'Bakery news'), (None, '')]:
            post.image, post.subtitle = image, subtitle
            post.save()
            main = self.get_soup(post.url).main
            self.observe('F-BLOG-009', 'photo=%s subtitle=%s' % (bool(image), bool(subtitle)),
                         [words(main, 'h1'), words(main, '.stand-first'), background(main)])

    # 기능: `/blog/tags/`(태그 없이)로 가면 안내 없이 블로그 목록으로 돌아온다 · F-BLOG-010 · T-BLOG-010-FUNC-001
    def test_no_tag(self):
        self.observe('F-BLOG-010', 'empty', self.redirect_result('/blog/tags/'))

    # 기능: 비공개 글의 주소로 직접 가면 404가 나온다 · F-BLOG-011 · T-BLOG-011-FUNC-001
    def test_unpublished_url(self):
        path = self.url(ARTICLE)
        BlogPage.objects.filter(title=ARTICLE).update(live=False)
        self.observe('F-BLOG-011', path, self.get(path).status_code)
