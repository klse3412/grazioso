# 원본 기능과 회귀 테스트

기준은 `legacy-start`의 커밋 `e6ce35a651f0db50841713cae149db1809024bd4`와 기존 `.venv`다.
`load_initial_data`로 별도 테스트 DB를 채우고 미디어도 임시 폴더에 둔다. API와 사이트맵의 호스트는 `127.0.0.1:8000`으로 고정했다.
기대값 187건은 원본 실행에서 한 번 수집했다. 이후 테스트는 `tests/expected/`를 읽기만 한다.

전체 실행은 `.\.venv\Scripts\python.exe manage.py test`로 한다. 한 기능을 확인하려면 명령 끝에 아래 실행 이름을 붙인다.
모바일 메뉴는 임시 프로필에서 Edge 또는 Chromium을 실행한다. 자동 탐색이 안 되면 환경 변수 `BAKERY_BROWSER`에 실행 파일 경로를 지정한다.
`tests/features.yaml`은 표준 JSON으로도 읽히는 YAML이다. 관련 파일은 같은 영역의 테스트를 함께 고를 수 있도록 영역 단위로 묶었다. 공통 설정과 기본 템플릿 변경 시 전체를 실행한다.

## 원본에서 확인한 차이와 주의점

- F-NAV-007 · F-PAGE-003 검색과 404의 탭 제목은 공백을 접으면 모두 `Wagtail demo bakery`다. 404 본문에는 `Page not found`가 나온다.
- F-BLOG-004 · 007 태그 결과는 트리 순서다. 링크 끝에 슬래시가 없다.
- F-BREAD-003 번호 링크는 `?page=&page=2`처럼 page를 두 번 쓴다.
- F-LOC-002 Reykjavik은 화·목 10시에도 영업 종료로 표시한다. 월요일 09시와 18시는 영업 중이다.
- F-FORM-003 오류 문구는 Subject를 비웠을 때만 보인다. 잘못된 이메일도 저장되지 않고 폼이 다시 보인다.
- F-SEARCH-004 페이지 이동 링크가 없어 두 번째 페이지는 주소로 확인한다.
- F-PAGE-004 · F-BLOG-009 홈 배경은 1080×339, The Great Icelandic Baking Show 사진은 1000×314다. 템플릿의 변환 요청 크기와 실제 파일 크기가 다르다.
- F-SEARCH-001 · F-DATA-002 bread 결과에는 Bagel을 포함한 6건이 있다. 2019년 검색어 3개와 날짜별 조회수를 보존한다.
- F-NAV-008 아이콘 링크·규칙·글꼴 응답을 확인한다. 실제 글리프 모양과 F-LOC-004 외부 지도 그림은 육안 확인 대상이다. 지도 키는 노출하지 않고 존재만 확인한다.
- F-PAGE-002 외부 임베드 제공자의 응답은 고정한다. F-PAGE-004 · 005는 테스트용 로컬 경로에서 파일을 열며 배포 서버 설정은 별도 확인 대상이다.

## 기능별 실행 이름

| 기능 | 테스트 | 실행 이름 | 비교 건수 |
|---|---|---|---:|
| F-NAV-001 | T-NAV-001-FUNC-001 | `tests.func.test_nav.NavTests.test_top_menu_items_and_links` | 8 |
| F-NAV-002 | T-NAV-002-FUNC-001 | `tests.func.test_nav.NavTests.test_current_section_menu_is_active` | 2 |
| F-NAV-003 | T-NAV-003-FUNC-001 | `tests.func.test_nav.NavTests.test_mobile_menu_opens` | 1 |
| F-NAV-004 | T-NAV-004-FUNC-001 | `tests.func.test_nav.NavTests.test_logo_links_home` | 1 |
| F-NAV-005 | T-NAV-005-FUNC-001 | `tests.func.test_nav.NavTests.test_breadcrumb_hidden_on_home` | 3 |
| F-NAV-006 | T-NAV-006-FUNC-001 | `tests.func.test_nav.NavTests.test_footer_text_on_every_page` | 12 |
| F-NAV-007 | T-NAV-007-FUNC-001 | `tests.func.test_nav.NavTests.test_missing_url_shows_site_404` | 1 |
| F-NAV-008 | T-NAV-008-FUNC-001 | `tests.func.test_nav.NavTests.test_footer_icon_links` | 2 |
| F-HOME-001 | T-HOME-001-FUNC-001 | `tests.func.test_home.HomeTests.test_hero_title_intro_and_image` | 1 |
| F-HOME-002 | T-HOME-002-FUNC-001 | `tests.func.test_home.HomeTests.test_cta_links_to_chosen_page` | 2 |
| F-HOME-003 | T-HOME-003-FUNC-001 | `tests.func.test_home.HomeTests.test_promo_area` | 2 |
| F-HOME-004 | T-HOME-004-FUNC-001 | `tests.func.test_home.HomeTests.test_featured_sections` | 6 |
| F-BLOG-001 | T-BLOG-001-FUNC-001 | `tests.func.test_blog.BlogTests.test_publication_order` | 1 |
| F-BLOG-002 | T-BLOG-002-FUNC-001 | `tests.func.test_blog.BlogTests.test_card_details` | 6 |
| F-BLOG-003 | T-BLOG-003-FUNC-001 | `tests.func.test_blog.BlogTests.test_tag_links` | 1 |
| F-BLOG-004 | T-BLOG-004-FUNC-001 | `tests.func.test_blog.BlogTests.test_tag_results` | 2 |
| F-BLOG-005 | T-BLOG-005-FUNC-001 | `tests.func.test_blog.BlogTests.test_unknown_tag` | 1 |
| F-BLOG-006 | T-BLOG-006-FUNC-001 | `tests.func.test_blog.BlogTests.test_empty_index` | 1 |
| F-BLOG-007 | T-BLOG-007-FUNC-001 | `tests.func.test_blog.BlogTests.test_article` | 1 |
| F-BLOG-008 | T-BLOG-008-FUNC-001 | `tests.func.test_blog.BlogTests.test_unpublished_in_lists` | 2 |
| F-BLOG-009 | T-BLOG-009-FUNC-001 | `tests.func.test_blog.BlogTests.test_article_header` | 3 |
| F-BLOG-010 | T-BLOG-010-FUNC-001 | `tests.func.test_blog.BlogTests.test_no_tag` | 1 |
| F-BLOG-011 | T-BLOG-011-FUNC-001 | `tests.func.test_blog.BlogTests.test_unpublished_url` | 1 |
| F-BREAD-001 | T-BREAD-001-FUNC-001 | `tests.func.test_bread.BreadTests.test_newest_first` | 1 |
| F-BREAD-002 | T-BREAD-002-FUNC-001 | `tests.func.test_bread.BreadTests.test_origin_and_type` | 12 |
| F-BREAD-003 | T-BREAD-003-FUNC-001 | `tests.func.test_bread.BreadTests.test_pagination` | 7 |
| F-BREAD-004 | T-BREAD-004-FUNC-001 | `tests.func.test_bread.BreadTests.test_bread_ingredients` | 2 |
| F-LOC-001 | T-LOC-001-FUNC-001 | `tests.func.test_loc.LocationTests.test_alphabetical` | 1 |
| F-LOC-002 | T-LOC-002-FUNC-001 | `tests.func.test_loc.LocationTests.test_opening_boundaries` | 11 |
| F-LOC-003 | T-LOC-003-FUNC-001 | `tests.func.test_loc.LocationTests.test_hours` | 2 |
| F-LOC-004 | T-LOC-004-FUNC-001 | `tests.func.test_loc.LocationTests.test_address_and_map` | 2 |
| F-LOC-005 | T-LOC-005-FUNC-001 | `tests.func.test_loc.LocationTests.test_location_cards` | 6 |
| F-GALLERY-001 | T-GALLERY-001-FUNC-001 | `tests.func.test_gallery.GalleryTests.test_collection_thumbnails` | 2 |
| F-PAGE-001 | T-PAGE-001-FUNC-001 | `tests.func.test_page.PageTests.test_about` | 1 |
| F-PAGE-002 | T-PAGE-002-FUNC-001 | `tests.func.test_page.PageTests.test_blocks` | 8 |
| F-PAGE-003 | T-PAGE-003-FUNC-001 | `tests.func.test_page.PageTests.test_title_and_description` | 7 |
| F-PAGE-004 | T-PAGE-004-FUNC-001 | `tests.func.test_page.PageTests.test_images` | 6 |
| F-PAGE-005 | T-PAGE-005-FUNC-001 | `tests.func.test_page.PageTests.test_styles_and_scripts` | 2 |
| F-SEARCH-001 | T-SEARCH-001-FUNC-001 | `tests.func.test_search.SearchTests.test_results` | 5 |
| F-SEARCH-002 | T-SEARCH-002-FUNC-001 | `tests.func.test_search.SearchTests.test_no_matches` | 1 |
| F-SEARCH-003 | T-SEARCH-003-FUNC-001 | `tests.func.test_search.SearchTests.test_no_query` | 1 |
| F-SEARCH-004 | T-SEARCH-004-FUNC-001 | `tests.func.test_search.SearchTests.test_pagination` | 6 |
| F-SEARCH-005 | T-SEARCH-005-FUNC-001 | `tests.func.test_search.SearchTests.test_header_form` | 1 |
| F-SEARCH-006 | T-SEARCH-006-FUNC-001 | `tests.func.test_search.SearchTests.test_hit_count` | 2 |
| F-FORM-001 | T-FORM-001-FUNC-001 | `tests.func.test_form.FormTests.test_fields` | 1 |
| F-FORM-002 | T-FORM-002-FUNC-001 | `tests.func.test_form.FormTests.test_thanks` | 1 |
| F-FORM-003 | T-FORM-003-FUNC-001 | `tests.func.test_form.FormTests.test_invalid_submission` | 7 |
| F-FORM-004 | T-FORM-004-FUNC-001 | `tests.func.test_form.FormTests.test_stored_values` | 8 |
| F-SITEMAP-001 | T-SITEMAP-001-FUNC-001 | `tests.func.test_sitemap.SitemapTests.test_public_urls` | 1 |
| F-API-001 | T-API-001-INT-001 | `tests.api.test_api.ApiTests.test_page_list` | 1 |
| F-API-002 | T-API-002-INT-001 | `tests.api.test_api.ApiTests.test_page_details` | 2 |
| F-API-003 | T-API-003-INT-001 | `tests.api.test_api.ApiTests.test_filters` | 8 |
| F-API-004 | T-API-004-INT-001 | `tests.api.test_api.ApiTests.test_images_and_documents` | 4 |
| F-DATA-001 | T-DATA-001-FUNC-001 | `tests.func.test_data.DataTests.test_pages_and_images_unchanged` | 4 |
| F-DATA-002 | T-DATA-002-FUNC-001 | `tests.func.test_data.DataTests.test_other_data_unchanged` | 3 |
