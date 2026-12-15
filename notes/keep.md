# 지킬 기능 체크리스트 — bakerydemo (2022 원본 → Wagtail 8.1 · Django 6 · Python 3.12)

작성일: 2026-12-15 · 상태: 초안(사용자 검토 전)

판을 올린 뒤에도 그대로여야 하는 기능을 한 줄에 하나씩 적는다. 이 한 줄이 테스트가 된다.

- 요청서(`notes/request.md`)의 8개 기능은 모두 포함한다. 요청서에 없어도 판을 올릴 때 같이 깨지기 쉬운 기능(홈·갤러리·일반 페이지·사이트맵·404 등)은 함께 지킨다.
- 범위: 유저 화면(`/`)과 외부 연동 API(`/api/v2/`). 관리 화면 `/admin/`, `/django-admin/`, `/documents/`, 개발용 주소(`/test404/` · `/test500/` · `/__debug__/`)는 제외한다.
- 정답의 출처: **2026-12-15에 현재(2022년 판) 사이트에서 실측한 값**이다(`bakerydemodb` · 개발 설정 · 검색은 DB 방식). 올리는 중에는 고치지 않는다. 값이 이상해 보이면 멈추고 사용자에게 묻는다.
- ★ = 판을 올릴 때 특히 깨지기 쉬운 기능(Wagtail 모듈 경로·API 응답 모양·jQuery 의존·시간 의존·템플릿 태그).
- 결정된 범위: 검색은 DB 검색만, 문의는 감사 화면까지(메일 발송 제외), 갤러리는 현재 이미지 수·제목 고정, 홈 추천 개수는 화면에 실제 보이는 값.
- 형식: `기능 ID 기능 한 줄` 아래에 「정답 데이터셋」을 `입력 → 정답`으로 적는다. 경계가 있는 기능은 경계의 양쪽을 적는다.
- ID 도메인은 `CLAUDE.md` 9절의 목록에 `PAGE`(일반 페이지·본문 블록)와 `DATA`(DB 데이터)를 더해 썼다(용어 사전 승인 필요).

## 메뉴·공통 (NAV)

- F-NAV-001 위 메뉴가 사이트 루트의 「메뉴에 표시」 자식 페이지를 순서대로 보여 준다
  - 정답 데이터셋 (입력 → 정답)
    - 홈(`/`) 요청 → 메뉴 6개: Breads · Locations · Blog · Gallery · Contact Us · About (이 순서)
    - 각 메뉴 링크 → `/breads/` `/locations/` `/blog/` `/gallery/` `/contact-us/` `/about/`
    - 메뉴 링크 6개를 하나씩 요청 → 모두 상태 200 (열리지 않는 메뉴가 없다)
    - 홈 → 로고와 메뉴로 모든 화면에 갈 수 있다 (요청서 「홈과 위 메뉴로 모든 화면에 간다」)
- F-NAV-002 지금 보는 섹션의 메뉴 항목에 활성(`active`) 표시가 붙는다
  - 정답 데이터셋
    - `/breads/` 요청 → Breads 항목만 활성
    - `/blog/` 요청 → Blog 항목만 활성
- ★ F-NAV-003 좁은 화면에서 ☰ 단추를 누르면 메뉴가 열린다 (jQuery 1.12.4 + bootstrap.js 3.3.7 의존)
  - 정답 데이터셋
    - ☰ 단추(`aria-label="Mobile menu"`) 누르기 전 → 메뉴(`#main-navigation`) 접힘
    - ☰ 단추 누른 뒤 → 메뉴 펼쳐짐, 메뉴 6개가 보인다
    - 자동 확인이 어려우면 브라우저로 직접 확인(사람 확인 항목)
- F-NAV-004 로고(The Wagtail Bakery)를 누르면 홈(`/`)으로 간다
  - 정답 데이터셋
    - 로고 링크 → `/`
- F-NAV-005 홈이 아닌 페이지에는 빵 부스러기가 보이고, 홈에는 안 보인다
  - 정답 데이터셋
    - `/` → 빵 부스러기 없음
    - `/breads/` → 빵 부스러기 있음 (마지막 항목 Breads)
    - 빵 상세 페이지 → Breads › 그 빵 이름
- F-NAV-006 모든 화면 아래에 푸터 문구가 보인다
  - 정답 데이터셋
    - 아무 화면 요청 → 「Copyright The Wagtail Bakery, 2019. All rights reserved.」 포함
- F-NAV-007 없는 주소는 404 화면이 나온다
  - 정답 데이터셋
    - `/nope/` (운영 설정, `DEBUG=False`) → 상태 404, 404 화면(제목 「404 - Page not found」)
    - 개발 설정(`DEBUG=True`)에서는 사이트의 404 화면이 아니라 Django 기술 404 화면이 나온다. 사이트 404 화면을 검증하려면 `DEBUG=False`로 확인한다
- ★ F-NAV-008 푸터에 아이콘 링크 3개(GitHub · Twitter · wagtail.org)가 보인다 (FontAwesome 글꼴 아이콘)
  - 근거: `includes/footer.html:8-28`, `includes/head.html:30-31`
  - 정답 데이터셋
    - 푸터 링크 → `https://github.com/wagtail/wagtail` · `https://twitter.com/wagtailcms` · `https://wagtail.org/`
    - 아이콘 → `fa-github` · `fa-twitter` · `fa-link` 글자 아이콘이 그려지고, 글꼴 파일 요청이 200
    - 판 올리기에서 `wagtailfontawesome`는 8.1과 맞지 않아 쓸 수 없다. 아이콘 CSS는 **프로젝트에 직접 포함**해 유지한다(기대값은 그대로 「아이콘이 그려진다」). 프런트 자산 교체는 판 올리기와 분리한다 — `notes/gap.md` R3

## 홈 (HOME)

- F-HOME-001 홈에 제목·소개 문구·배경 이미지가 보인다
  - 정답 데이터셋
    - `/` → 제목 「Welcome to the Wagtail Bakery!」, 소개 「A sample site designed to demonstrate the capabilities of the Wagtail Content Management System.」, 배경 이미지 있음
- F-HOME-002 행동 유도 문구(CTA)가 지정한 페이지로 이어진다
  - 정답 데이터셋
    - `/` → 문구 「Learn more about Wagtail」, 링크 `/about/` (CTA 링크 있음)
    - CTA 링크를 비운 데이터 → 문구만 보이고 링크는 없다
- F-HOME-003 홍보 영역이 보인다
  - 정답 데이터셋
    - `/` → 홍보 제목 「Our most excellent bread」와 홍보 이미지·문구
    - 홍보 이미지·제목·문구가 모두 비어 있는 데이터 → 홍보 영역 없음
- F-HOME-004 추천 섹션 3개가 제목과 함께 자식 페이지를 개수 제한대로 보여 준다
  - 정답 데이터셋
    - 섹션 1 「Breads」(빵 11개) → 4개까지: Anadama · Anpan · Appam · Arepa
    - 섹션 2 「Locations」(매장 6개) → 3개까지: Hof · Reykjavik · Vik
    - 섹션 3 「Blog」(글 6개) → 6개 모두: Tracking Wild Yeast · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread · Desserts with Benefits
    - 섹션을 비운 데이터 → 그 섹션 제목과 항목 모두 안 보인다

## 블로그 (BLOG)

- F-BLOG-001 글 목록이 게시일 **내림차순**이다
  - 정답 데이터셋
    - `/blog/` → 6개: The Great Icelandic Baking Show(2019-03-21) · Desserts with Benefits(2019-02-24) · Bread and Circuses(2019-02-14) · The Joy of (Baking) Soda(2019-02-08) · The Greatest Thing Since Sliced Bread(2019-02-02) · Tracking Wild Yeast(2019-01-12)
- F-BLOG-002 목록 카드에 제목·소개(15단어까지 줄임)·게시일·저자가 보인다
  - 정답 데이터셋
    - The Joy of (Baking) Soda → 저자 「Lightnin' Hopkins, Roberta Johnson」(쉼표로 구분)
    - 소개가 15단어보다 길다 → 15단어에서 줄임 표시(…)
- F-BLOG-003 목록 위에 태그 목록(글에 쓰인 태그, 중복 없이 정렬)이 보인다
  - 정답 데이터셋
    - `/blog/` → 태그 8개: baking · dessert · fermentation · fire · grain · sandwich · soda · yeast
- F-BLOG-004 태그를 누르면 그 태그의 글만 남고 「Viewing all blog posts by …」 문구가 뜬다
  - 정답 데이터셋
    - `/blog/tags/yeast/` → 글 3개(Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda)만, 문구 「Viewing all blog posts by yeast」
    - `/blog/tags/dessert/` → 글 1개(Desserts with Benefits)만
    - 태그 글 순서는 현재 출력 그대로 고정한다(글 트리 순서이며 게시일순이 아니다 — 아래 확인 필요 항목 참고)
- F-BLOG-005 없는 태그 주소로 가면 안내 메시지와 함께 블로그 목록으로 돌아온다
  - 정답 데이터셋
    - `/blog/tags/zzz/` → 302 `/blog/`, 안내 「There are no blog posts tagged with "zzz"」
- F-BLOG-006 글이 하나도 없으면 안내 문구가 뜬다
  - 정답 데이터셋
    - 글 0개 데이터 → 「Oh, snap. Looks like we were too busy baking to write any blog posts. Sorry.」
- F-BLOG-007 글 화면에 제목·소개·저자(사진+이름)·게시일·본문·태그 링크가 보인다
  - 정답 데이터셋
    - The Great Icelandic Baking Show → 저자 「Lightnin' Hopkins」, 게시일 2019-03-21, 태그 grain · fermentation (각 태그 링크는 `/blog/tags/<태그>/`)
- F-BLOG-008 공개 상태가 아닌 글은 목록과 태그 화면에 나오지 않는다
  - 정답 데이터셋
    - 글 6개 중 1개를 비공개로 한 데이터 → 목록 5개, 그 글이 속한 태그 화면에서도 빠진다
- F-BLOG-009 글 화면에 부제와 큰 사진이 보이고, 사진이 없으면 사진 없이 제목만 보인다
  - 근거: `base/include/header-hero.html:3-29`, `blog/blog_page.html:6-7`
  - 정답 데이터셋
    - 사진·부제가 있는 글 → 큰 사진(1920×600) 위에 제목과 부제
    - 사진이 없는 글 → 사진 없이 제목(부제가 있으면 부제도)
- F-BLOG-010 `/blog/tags/`(태그 없이)로 가면 안내 없이 블로그 목록으로 돌아온다
  - 근거: `blog/models.py:181-191`
  - 정답 데이터셋
    - `/blog/tags/` → 302 `/blog/`, 안내 메시지 없음
- F-BLOG-011 비공개 글의 주소로 직접 가면 404가 나온다
  - 근거: `blog/models.py:172-174` · `207-210`
  - 정답 데이터셋
    - 비공개로 바꾼 글의 주소 → 404

## 빵 (BREAD)

- F-BREAD-001 빵 목록이 최초 게시일 **내림차순**이다
  - 정답 데이터셋
    - `/breads/` → Bolani · Black bread · Bhakri · Bazin · Bammy · Baguette · Bagel · Arepa · Appam · Anpan · Anadama (11개)
- F-BREAD-002 목록 카드에 빵마다 사진·제목·원산지·종류가 보인다 (없는 값은 그 줄이 안 보인다)
  - 정답 데이터셋
    - Bolani → 원산지 Afghanistan, 종류 Flatbread
    - Bhakri → 원산지 「India / Pakistan」(두 줄), 종류 Unleavened Flatbread
    - Baguette → 원산지 France, 종류 Yeast bread
    - 원산지·종류가 비어 있는 빵 → 그 줄 없음
- F-BREAD-003 목록은 12개씩 나뉘고 페이지 이동이 동작한다
  - 정답 데이터셋
    - 빵 11개(현재) → 1페이지에 11개
    - 빵 12개 → 1페이지에 12개
    - 빵 13개 → 1페이지 12개, 2페이지 1개
    - `?page=999`(범위 밖) → 마지막 페이지, `?page=abc`(숫자 아님) → 첫 페이지
- F-BREAD-004 빵 화면에 제목·소개·본문·사진·원산지·종류·재료가 보인다
  - 정답 데이터셋
    - Baguette → 원산지 France, 종류 Yeast bread, 재료 항목 없음 (현재 DB의 빵 11개 모두 재료가 비어 있음을 실측. 재료 5개는 있으나 어느 빵에도 연결돼 있지 않다)
    - 재료를 연결한 빵(테스트 데이터를 만든다) → 재료 이름이 목록으로 보인다

## 매장 (LOC)

- F-LOC-001 매장 목록이 제목 가나다(알파벳)순이다
  - 정답 데이터셋
    - `/locations/` → Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik (6개)
- ★ F-LOC-002 매장 화면에 지금 영업 중이면 「This location is currently open」, 아니면 「Sorry, this location is currently closed」가 뜬다 (현재 시각 기준, 시간대 처리 없음)
  - 정답 데이터셋 (시각을 고정해서 확인한다)
    - Reykjavik 월요일 10:00 → 영업 중 (월 09:00–18:00)
    - Reykjavik 월요일 09:00 · 18:00 (경계) → 영업 중 (경계 포함)
    - Reykjavik 월요일 08:59 · 18:01 → 영업 종료
    - Reykjavik 일요일 12:00 → 영업 종료 (일요일 휴무)
    - Selfoss 화요일 12:00 → 영업 종료 (화요일 휴무)
    - **현재 동작 그대로 고정**: Reykjavik 화요일 10:00 → 영업 종료, 목요일 10:00 → 영업 종료. 화·목은 영업시간 안이어도 항상 「closed」다(코드가 `TUE`·`THU`로 비교하는데 DB 값은 `TUES`·`THUR`이라 일치하지 않는다. `locations/models.py:185-197`, 기존 판·목표 판 모두 같음). 원래 의도와 달라도 올리는 중에는 고치지 않고, 고칠지는 사용자가 따로 정한다
    - 월·수·금 10:00 → 영업 중
- F-LOC-003 요일별 영업시간이 보이고 휴무일은 「Closed」로 보인다
  - 정답 데이터셋
    - Reykjavik → MON 09:00–18:00 · TUES 09:00–20:00 · WED 06:00–18:00 · THUR 09:00–22:00 · FRI 09:00–18:00 · SAT 09:00–13:00 · SUN Closed (화면 표기 형식은 P2 스냅샷으로 고정)
    - Vik → FRI Closed, SUN 09:00–12:00
- F-LOC-004 주소와 지도(위도·경도·지도 키)가 보인다
  - 정답 데이터셋
    - Reykjavik → 위도 64.144018, 경도 -21.950953을 지도 요소에 담는다. 주소는 줄바꿈 그대로
    - Akranes → 위도 64.3214253 (쉼표 뒤 공백 없는 입력도 처리)
    - 지도 그림 자체는 외부 서비스라 자동 확인 대상이 아니다(사람 확인 항목)
- F-LOC-005 매장 목록 카드에 사진·이름·주소·Map 링크가 보인다
  - 근거: `locations/locations_index_page.html:16-28`
  - 정답 데이터셋
    - `/locations/` 각 매장 → 사진(660×270), 이름, 주소, 「Map」 링크 `https://google.com/maps/?q=<위도,경도>`
    - Reykjavik → 「Map」 링크 `https://google.com/maps/?q=64.144018, -21.950953`

## 갤러리·일반 페이지 (GALLERY · PAGE)

- F-GALLERY-001 갤러리에 선택한 컬렉션의 이미지가 썸네일과 제목으로 나온다
  - 정답 데이터셋
    - `/gallery/` → 컬렉션 「Bakeries」의 이미지 11장, 각각 썸네일과 제목 (제목 목록은 P2에서 기록해 고정)
    - 컬렉션이 없는 갤러리 → 이미지 없음
- F-PAGE-001 일반 페이지와 본문 블록(제목·문단·인용·이미지·임베드)이 그려진다
  - 정답 데이터셋
    - `/about/` → 상태 200, 제목 About, 본문 블록이 그대로 그려진다
- F-PAGE-002 본문 블록 5종이 각각 그려진다 (F-PAGE-001을 블록별로 나눈 것)
  - 근거: `base/blocks.py:22-67`, `templates/blocks/*.html`
  - 정답 데이터셋
    - 제목 블록 H2 · H3 · H4 → 각각 `<h2>` · `<h3>` · `<h4>` (`heading_block.html:6-15`)
    - 크기를 비운 제목 블록 → 아무것도 그려지지 않는다
    - 이미지 블록 → 600×600 그림과 「캡션 - 출처」 (`image_block.html:4-5`)
    - 인용 블록 → 인용문과 이름 (`blockquote.html:3-4`)
    - 임베드 블록 → 임베드 내용 (`embed_block.html:3`)
    - 문단 블록 → 서식 있는 글 (`paragraph_block.html:1`)
- F-PAGE-003 화면 제목(`<title>`)과 설명(`description`)이 정해진 꼴이다
  - 근거: `includes/head.html:11-23`, `search/search_results.html:4`, `404.html:3`
  - 정답 데이터셋
    - 아무 페이지 → 제목이 「Wagtail demo bakery <SEO 제목 또는 제목>」 꼴, 설명은 검색 설명(없으면 빈 값). 공백·줄바꿈까지 정확한 값은 P2 스냅샷으로 고정
    - 검색 화면 → 「Search」, 결과가 있으면 「Search results」
    - 없는 주소 → 「404 - Page not found」
- ★ F-PAGE-004 이미지 변환(썸네일·배경)이 만들어지고 파일이 열린다 (Pillow 의존)
  - 근거: `home_page.html:7` · `breads_index_page.html:20` · `blog_index_page.html:30` · `locations_index_page.html:21` · `tags/gallery.html:4` · `blocks/image_block.html:4` · `blog_page.html:20` · `header-hero.html:4`
  - 정답 데이터셋
    - `/` 배경 이미지 주소 요청 → 200, 이미지, 1920×600
    - `/breads/` 첫 카드 이미지 → 200, 180×180
    - `/blog/` 첫 카드 이미지 → 200, 850×450
    - `/locations/` 첫 카드 이미지 → 200, 660×270
    - `/gallery/` 썸네일 → 200, 285×200
    - 저자 사진 → 200, 50×50
- ★ F-PAGE-005 화면이 쓰는 정적 파일(CSS · JS · 글꼴)이 열린다
  - 근거: `includes/head.html:27-41`(CSS 7개), `base.html:42-43`(JS 2개: jquery-1.12.4 · bootstrap), `settings/production.py:92`(옛 정적 파일 설정 `STATICFILES_STORAGE`, 올릴 때 확인)
  - 정답 데이터셋
    - 홈 화면이 가리키는 CSS · JS 주소를 모두 요청 → 모두 200, 알맞은 형식

## 검색 (SEARCH, DB 검색)

- F-SEARCH-001 검색어를 넣으면 맞는 글·빵·매장이 나오고 「You searched for “…”」가 보인다
  - 정답 데이터셋
    - `bread` → 6건: Bagel · Black bread · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread (**6건이 기대값이다.** 시험 이관에서는 Bagel이 빠져 5건이 나왔다. 기대값을 바꾸지 않고, 원인을 조사해 코드·설정으로 6건에 맞춘다 — `notes/gap.md` R1)
    - `sourdough` → 1건: The Greatest Thing Since Sliced Bread
    - `Iceland` → 7건: 매장 6개(Hof · Reykjavik · Vik · Selfoss · Höfn · Akranes) + The Great Icelandic Baking Show
    - `baguette` → 1건: Baguette
    - 결과 항목 앞의 종류 표시 (`search_results.html:20-29`) → 글은 「Blog post:」, 매장은 「Location:」, 빵은 「Bread」(콜론 없음), 검색 설명이 있으면 함께 보인다
- F-SEARCH-002 결과가 없으면 「No results found」가 뜬다
  - 정답 데이터셋
    - `zzzzqq` → 0건, 「No results found」
- F-SEARCH-003 검색어가 비어 있으면 결과 없이 빈 검색 화면이 나온다
  - 정답 데이터셋
    - `/search/` (검색어 없음) → 상태 200, 결과 없음, 문구 「You didn’t search for anything!」 (`search_results.html:35-36`)
- F-SEARCH-004 결과가 10개씩 나뉘고 잘못된 페이지 번호가 처리된다
  - 정답 데이터셋
    - 결과 10개 → 1페이지, 11개 → 1페이지 10개 + 2페이지 1개
    - `?page=999` → 마지막 페이지, `?page=abc` → 첫 페이지
- F-SEARCH-005 위쪽 검색창에서 보내면 검색 화면으로 간다
  - 정답 데이터셋
    - 검색창 `q=bread` 제출 → `/search?q=bread`로 요청, 결과 화면
- F-SEARCH-006 검색하면 검색어가 기록된다 (화면에 안 보이는 결과)
  - 근거: `search/views.py:38-41` (`Query.get(...).add_hit()`)
  - 정답 데이터셋
    - `bread` 검색 → 그 검색어의 조회수 +1
    - 검색어 없이 `/search/` → 기록 없음

## 문의 (FORM, 감사 화면까지)

- F-FORM-001 문의 화면에 폼 항목과 필수 표시가 보인다
  - 정답 데이터셋
    - `/contact-us/` → 항목 5개: Subject(한 줄) · Your Name(한 줄) · Your Email(이메일) · Purpose(드롭다운) · Body(여러 줄), 모두 필수(`*`), Purpose 선택지는 「Comment, Question, Feedback」
- ★ F-FORM-002 문의를 보내면 감사 화면이 뜬다
  - 정답 데이터셋
    - 모든 필수 항목을 채워 전송 → 감사 문구 「Thanks! We've received your message and will get back to you shortly.」
- F-FORM-003 필수 항목을 비우면 오류가 보이고 감사 화면으로 가지 않는다
  - 정답 데이터셋
    - Subject 비움 → 오류 문구 표시, 감사 화면 아님
    - Your Email에 형식이 틀린 값 → 오류 표시
- ★ F-FORM-004 보낸 문의가 DB에 저장된다 (화면에 안 보이는 결과)
  - 근거: `base/models.py:342` (`FormPage`가 `AbstractEmailForm`을 상속). 현재 DB에 제출 1건이 있다
  - 정답 데이터셋
    - 필수 항목을 모두 채워 전송 → 제출 수 +1, 저장된 값(Subject · Your Name · Your Email · Purpose · Body)이 보낸 값과 같고 보낸 페이지는 Contact Us
    - 필수 항목을 비워 전송 → 제출 수 그대로
- 제외: 문의 메일 발송은 이번 범위 밖이다(요청서에 없고, 개발 설정은 메일을 콘솔에만 출력해 확인할 수 없다 — `settings/dev.py:5`). 받는 사람·제목 값은 DB에 있다(`us@example.com` · 「Contact message from Wagtail Demo site」)

## 사이트맵 (SITEMAP)

- F-SITEMAP-001 `/sitemap.xml`이 공개 페이지 주소를 담아 응답한다
  - 정답 데이터셋
    - `/sitemap.xml` → 상태 200, XML, 공개 페이지 주소 포함 (현재 응답 크기 2,817바이트는 참고값)

## 외부 연동 API (API)

- ★ F-API-001 `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다
  - 정답 데이터셋
    - `/api/v2/pages/` → `meta.total_count` 30, 각 항목의 키는 `id` · `meta` · `title`만, `meta`의 키는 `type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`
    - 첫 항목 → id 60, type `base.HomePage`, slug `home`, title 「Welcome to the Wagtail Bakery!」, locale `en`
    - `detail_url`은 요청한 주소 기준이다(예: `http://127.0.0.1:8000/api/v2/pages/60/`)
- F-API-002 `/api/v2/pages/<id>/` 상세 응답이 그대로다
  - 정답 데이터셋
    - `/api/v2/pages/60/` → 홈 페이지 상세(현재 응답을 P2 스냅샷으로 고정)
    - 없는 id → 404 오류 JSON
- F-API-003 `/api/v2/pages/`의 필터가 그대로 동작한다
  - 정답 데이터셋
    - `?type=blog.BlogPage&limit=2` → `total_count` 6, 항목 2개 (id 62 「Tracking Wild Yeast」 …)
    - `?type=breads.BreadPage` → `total_count` 11
    - `?fields=origin`(API에 노출 안 된 필드) → 상태 400, 「unknown fields: origin」
    - `?order=-id&limit=3` → id 내림차순 3개
    - `?search=bread`, `?child_of=<페이지 id>`, `?slug=home`, `/api/v2/pages/find/?html_path=/breads/` → Wagtail 기본 기능이 `api.py:13`에서 그대로 열려 있다. 현재 응답을 P2에서 기록해 고정한다
- F-API-004 `/api/v2/images/` · `/api/v2/documents/` 응답이 그대로다
  - 정답 데이터셋
    - `/api/v2/images/` → `total_count` 37, 항목 키 `id` · `meta` · `title`
    - `/api/v2/documents/` → `total_count` 0
    - `/api/v2/images/<실제 이미지 id>/` → 이미지 상세(현재 응답을 P2에서 기록해 고정). 없는 id → 404 「No Image matches the given query.」

## 데이터 (DATA)

- ★ F-DATA-001 DB의 페이지와 이미지가 그대로다
  - 정답 데이터셋
    - 페이지 31개(공개 31개): Root 1 · HomePage 1 · BreadsIndexPage 1 · BreadPage 11 · LocationsIndexPage 1 · LocationPage 6 · BlogIndexPage 1 · BlogPage 6 · GalleryPage 1 · FormPage 1 · StandardPage 1
    - 이미지 37개, 문서 0개, 컬렉션 「Bakeries」의 이미지 11개
    - 기준점에서 DB 파일 해시를 기록하고, 올린 뒤 같은 값인지 비교한다
- ★ F-DATA-002 페이지·이미지 말고 다른 DB 데이터도 그대로다
  - 정답 데이터셋
    - 사람(People) 4 · 푸터 문구 1 · 빵 종류 18 · 원산지 25 · 재료 5 · 태그 13 · 컬렉션 4
    - 문의 제출 1 · 검색어 기록 3 (chocolate · london · circus, 2019년 조회 기록). **이관 후에도 3건이 그대로여야 한다**(시험 이관에서 3건이 사라지는 것이 확인됨 → 지키는 방법은 올리는 단계에서 정한다, `notes/gap.md` R2)
    - 올리는 중 만든 테스트용 제출·검색어는 따로 센다. 원본 DB에는 테스트를 돌리지 않는다(검색은 검색어를 기록한다)
    - 이미지 변환 기록(Rendition) 54개는 올리면서 다시 만들어질 수 있어 비교 대상이 아니다(참고값)

## 시험 이관(2026-12-15)으로 정정한 것

- F-LOC-002: 화·목은 항상 「closed」(현재 동작 그대로 고정)
- F-NAV-007: 사이트 404 화면은 `DEBUG=False`에서만 확인된다
- F-DATA-002: 검색어 기록은 8건이 아니라 **3건**이다(5건은 조사 중 내가 남긴 것이었고 2026-12-15에 되돌렸다)
- F-SEARCH-001 · F-NAV-008: 시험 이관에서 달라진 점과 기대값 유지 결정을 덧붙였다

## 사용자가 확인할 것 (확인 필요)

1. **태그 화면의 글 순서**: 블로그 목록은 게시일 내림차순인데, 태그 화면(`/blog/tags/yeast/`)은 정렬 지정이 없어서 글 트리 순서로 나옵니다(코드 근거 `blog/models.py`의 `get_posts`). 그대로 고정하겠습니다. 게시일순으로 바꾸길 원하면 말씀해 주세요(그러면 기능이 바뀝니다).
2. **영업 상태 시각**: `is_open()`이 서버 현재 시각을 씁니다. 테스트는 시각을 고정해서 위 경계값을 확인해야 합니다.
3. **빵 목록 페이지 이동 링크**: 현재 코드가 만드는 번호 링크(`?page=…&page=N` 꼴)는 어색합니다. 지금 값 그대로 고정하고 고치지 않습니다.
4. **사람이 직접 확인할 것**: ☰ 모바일 메뉴 동작(F-NAV-003), 지도 그림(F-LOC-004)은 브라우저로 눈으로 확인합니다.
5. **ID 도메인 `PAGE` · `DATA` 추가**를 승인해 주세요(`docs/glossary.md`가 생기면 거기에 기록).
6. **재료가 연결된 빵이 현재 DB에 없습니다.** F-BREAD-004의 재료 표시는 테스트 데이터를 만들어 확인합니다.
7. **빠진 기능 점검(2026-12-15)으로 13개를 더했습니다**: F-NAV-008 · F-BLOG-009~011 · F-LOC-005 · F-PAGE-002~005 · F-SEARCH-006 · F-FORM-004 · F-DATA-002, 그리고 F-SEARCH-001/003, F-FORM-001, F-API-003/004 보강. 문의 메일 발송은 제외했습니다.
8. **사용하지 않는 코드는 지키지 않습니다**: `tags/sidebar_menu.html` · `tags/table_of_contents_menu.html`(어디서도 쓰지 않는 죽은 코드), 다국어(영어 하나뿐), 리다이렉트(0건), 편집자 도구 `wagtailuserbar`(`/admin/` 범위 밖).
