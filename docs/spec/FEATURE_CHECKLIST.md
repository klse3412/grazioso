# 기능 체크리스트 — bakerydemo (Wagtail 2.16 → 8.1 · Django 4.0 → 6.1 · Python 3.10 → 3.12)

작성일: 2026-12-15 · 상태: **초안**(사용자 검토 전) · 소스코드·테스트 데이터·테스트 코드는 만들지 않았다(설계만).

## 0. 요약

1. 기존 `notes/keep.md`의 **기능 55개**(ID 유지)에, 3관점(기능·확장성·보안) 분석에서 나온 **새 기능 18개**를 더해 **73개**로 정리했다. 기능마다 목적·사전 조건·입력·행동·기대 결과·데이터·커버리지 예시를 적었다(5절).
2. 데이터는 **저장소의 fixture(`base/fixtures/bakerydemo.json`, 페이지 31 · 이미지 37 · 검색어 3)를 테스트 DB에 올려 정답으로 쓰고**, 경계 케이스만 Factory로 덧붙이는 구성을 제안한다(3절). 원본 `bakerydemodb`는 건드리지 않는다.
3. 분석 중 **keep.md와 다를 가능성이 높은 곳 8건**을 찾았다(7절). 코드로는 확인했지만 화면 출력으로 확인하지 못해서, `keep.md`는 고치지 않고 P2에서 실제 출력으로 확정한다.

## 반드시 파악할 내용

| # | 내용 | 왜 중요한가 |
|---|---|---|
| 1 | **검색 파라미터는 `q`다**(`search/views.py:15`). 요청 문구의 `?query=`는 무시되고 「검색어 없음」 화면이 나온다. 쓰지 않는 `search_box.html`(`name="query"`)이 따로 있다 | `?query=`로 테스트를 짜면 모든 검색 기대값이 어긋난다 |
| 2 | 현재 DB에는 **비공개 페이지·제한 페이지가 0건**이다(31개 모두 공개). 「비공개는 안 나온다」 류 기능은 테스트가 데이터를 직접 만들어야 한다 | fixture만으로는 이 기능을 검증할 수 없다 |
| 3 | 정답은 **현재 사이트가 내는 값**이다. 이상해 보이는 동작(화·목 항상 closed 등)은 고치지 않고 「🐞 의심」으로 표시해 그대로 고정한다 | 올리는 중에 고치면 현대화 검증이 무의미해진다 |
| 4 | 이 문서의 「확인 수준」: ✔ 실측(실행·DB 조회) · ◐ 코드 읽음 · ? 추정. **서브에이전트 3개의 보고는 코드·DB를 읽은 것이고, 화면 렌더 실측은 거의 없다.** 핵심 몇 건(검색창·폼 오류·빵 이동 막대·검색 템플릿)은 작성자가 코드로 직접 다시 확인했다 | 추정을 정답처럼 굳히지 않기 위해서다 |
| 5 | 서브에이전트 보고는 **모델 출력이라 근거 자료일 뿐**이다. 사용자 승인 없이 `keep.md`·`CLAUDE.md`에 반영하지 않았다 | 규칙: 모호하면 묻고, 문서는 확정 후 고친다 |

## 1. 읽는 법

- **ID**: `F-{DOMAIN}-{NNN}`(`CLAUDE.md` 9절). 기존 55개는 그대로, 새 ID는 각 도메인의 마지막 번호 다음부터. 「NEW」 표시. ID는 재사용하지 않는다.
- **★** 올릴 때 특히 깨지기 쉬움. **🐞** 의심 버그·이상 동작(현재 동작 그대로 고정, 수정 금지). **❓** 확인되지 않음(P2에서 실제 출력으로 확정). **정정** keep.md와 다를 가능성(7절).
- **정답 데이터셋**(입력 → 정답)의 원본은 `notes/keep.md`다. 이 문서의 「커버리지 예시」는 그 값에 경계·비정상·누락·상태 케이스를 더한 것이다.
- **TYPE 예정**: FUNC(화면 기능) · INT(API·연동) · REG(올리기 전후 비교). 테스트 ID는 `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}`로 나중에 붙인다(지금은 만들지 않음).
- 범위: 유저 화면(`/`)과 `/api/v2/`. 제외: `/admin/`, `/django-admin/`, `/documents/`, 개발용 주소(`/test404/` · `/__debug__/`), 메일 발송.

## 2. 3관점 분석 종합

| 관점 | 한 일 | 이 문서에 반영한 것 | 채택하지 않은 것 |
|---|---|---|---|
| **기능** | keep.md 55개와 코드·템플릿·DB 대조. 새 ID 후보 14개, 정정 7~10건, 연계 동작 8건, 의심 버그 17건 | 새 ID 11개(NAV-009 · HOME-005 · BLOG-012/013 · BREAD-005 · LOC-006 · PAGE-007 · SEARCH-007 · FORM-005 · SITEMAP-002 · API-005), 정정(7절), 연계(6절), 의심(8절) | F-SEARCH-008(검색어 정규화)은 **F-SEARCH-006 커버리지 행**으로, F-GALLERY-002는 **F-GALLERY-001 행**으로 합침(중복 방지) |
| **확장성** | 데이터 구축 흐름, Fixture·Factory 후보, 의존 그래프, 파라미터화 묶음, 매핑 구조, 재현성 위험 12건 | 3절 전체, 9절 매핑 스텁 | `conftest.py`는 `tests/helpers.py`로 바꿈(Q6 해소: Django 기본 테스트). YAML은 **보류**(PyYAML 미결정, 11절 3번) |
| **보안** | 코드에서 관측되는 보안·권한·입력 검증 동작과 설정 위험 | 새 ID 7개(PAGE-006 · SEARCH-008/009 · FORM-006/007 · API-006/007), 설정·배포 참고(8절) | 보안 도메인 ID는 만들지 않고 기존 도메인에 둠(`CLAUDE.md` DOMAIN 목록 유지). `/admin/` 노출 여부, 정적 보안 헤더는 범위 밖이라 제외 |

종합 결과 새 ID는 **18개**다: NAV 1 · HOME 1 · BLOG 2 · BREAD 1 · LOC 1 · PAGE 2 · SEARCH 3 · FORM 3 · SITEMAP 1 · API 3.

## 3. 데이터 구축 흐름 (공통)

### 3.1 흐름

| 단계 | 할 일 | 비고 |
|---|---|---|
| ① 초기 상태 | 테스트 DB 생성(마이그레이션이 만드는 기본 Site·기본 페이지 존재) → 기본 Site·기본 페이지를 지운 뒤 fixture `bakerydemo.json` 적재 → `update_index` | `base/management/commands/load_initial_data.py:36-42`가 같은 순서. fixture는 페이지 31 · 이미지 37 · 컬렉션 4 · 태그 13 · People 4 · 영업시간 42 · 폼 필드 5 · 제출 1 · 검색어 3(작성자가 파일에서 직접 센 값 ✔). 원본 DB 대신 테스트 DB만 쓴다 |
| ② 사전 데이터 | 경계·상태 케이스에 필요한 데이터를 Factory로 **fixture 위에 덧붙임**(빵 N개, 비공개 글, 재료 연결 빵 등) | fixture에는 비공개·제한 페이지, 재료 연결 빵, 빈 태그 글, 임베드 블록이 없다 |
| ③ 입력 구성 | 정답 데이터셋 한 줄(URL · 쿼리 · POST 값 · 고정 시각)이 파라미터화 한 행 | `CLAUDE.md` 8절 테스트 표준 4번 |
| ④ 기대 결과 | 현재 판에서 캡처한 값(화면 문구 · 응답 JSON · 개수)을 `tests/expected/`에 고정(2026-12-15 폴더 이름 확정). 올리는 중 수정 금지 | 정답 출처는 「현재 사이트가 실제로 내는 결과」 |

### 3.2 공통 Fixture·Factory 후보

| 이름 | 하는 일 | 선행 의존 | 재사용 기능(도메인) |
|---|---|---|---|
| `baseline_data` (Fixture) | 3.1 ①의 적재 전부 | 기본 Site·Page 삭제 | 거의 전부 |
| `temp_media_root` (Fixture) | 임시 미디어 폴더에 `base/fixtures/media/original_images`를 복사 | 임시 폴더 | PAGE-004, 이미지가 나오는 화면 |
| `frozen_now(요일, 시:분)` (Fixture) | `locations.models`의 현재 시각을 고정 | 없음 | LOC-002 |
| `empty_site` (Fixture) | Site + 빈 홈만 있고 지수 페이지 없음 | Site → HomePage | BLOG-006 · HOME-003/004/005 |
| `make_page` / `make_bread` / `make_blog_post` / `make_location` / `make_home` / `make_standard_page` / `make_image` / `make_snippets` / `submit_contact` (Factory) | 조건에 맞는 데이터를 만든다. 페이지는 treebeard라 부모 아래 `add_child`가 필요 | 부모 페이지 유형 제약(예: 빵은 `BreadsIndexPage` 아래만) | 해당 도메인 경계·상태 케이스 |

Factory 제약(코드 근거, 확장성 분석 ◐): 빵은 `BreadsIndexPage` 아래만(`breads/models.py:147`), 블로그 글은 `BlogIndexPage` 아래만(`blog/models.py:126`), 매장은 `LocationsIndexPage` 아래만(`locations/models.py:209`), `LocationOperatingHours.closed`는 기본값이 없어 `False`를 명시해야 한다(`locations/models.py:37-41`), `hero_text`·`hero_cta`는 필수(`base/models.py:154-161`).

### 3.3 데이터 의존 관계

```
Site(127.0.0.1:8000, root=HomePage) → HomePage
  ├ BreadsIndexPage → BreadPage ×11 ── Country 25 · BreadType 18 · (Ingredient 5, 미연결) · Image
  ├ LocationsIndexPage → LocationPage ×6 → LocationOperatingHours ×7씩(42)
  ├ BlogIndexPage → BlogPage ×6 ── People 4 · Tag 13(글에 쓰인 것 8) · Image
  ├ GalleryPage → Collection 「Bakeries」 → Image 11장
  ├ FormPage(Contact Us) → FormField ×5 → FormSubmission 1
  └ StandardPage(About)
FooterText 1 (모든 화면 하단) · Collection 4 → Image 37 → 원본 파일 → Rendition(요청 때 생성, 개수는 비교 제외)
검색 인덱스: Page·Image·People 전부(update_index 필요)
```

### 3.4 도메인별 구축 흐름

| 도메인 | 초기 상태 | 사전 데이터 | 입력 구성 | 기대 결과 정의 |
|---|---|---|---|---|
| NAV · HOME | `baseline_data` | 하위 메뉴·빈 홈은 Factory(`make_home`, `make_page`) | URL | 메뉴 6개 · 문구 (keep.md 값) |
| BLOG | `baseline_data` | 비공개 글·빈 태그·동률 날짜 글은 `make_blog_post` | URL · 태그 | 제목 순서 · 건수 · 문구 |
| BREAD | `baseline_data` | 페이지네이션 경계는 `make_bread`(**`first_published_at` 고유 지정** — 정렬 안정) | `?page=` | 페이지별 항목 수 |
| LOC | `baseline_data` + `frozen_now` | 영업시간 변형은 `make_location` | (매장, 요일, 시:분) | open/closed 문구 |
| SEARCH | `baseline_data`(+`update_index`) | 10건 초과 결과는 고유 단어 데이터 Factory | `q`, `page` | 건수 · 이름 · 문구 · 검색어 기록 전후 차이 |
| FORM | `baseline_data` | — | POST 필드 5개(항목 하나씩 비움) | 감사 화면/오류 · 제출 수 전후 차이 |
| API | `baseline_data` | 비공개·제한 데이터는 Factory | URL · 쿼리 | 상태 코드 · `total_count` · 키 |
| DATA | **복사본 DB**(기준점 `backup/`) | — | 개수 조회 | 31 · 37 · 3 등 개수와 해시 |

### 3.5 파라미터화 묶음 (같은 골격, 입력만 교체)

| 묶음 | 골격 | 파라미터 열 | 경계 | 기능 |
|---|---|---|---|---|
| A 목록 순서 | GET → 제목 순서 비교 | URL → 제목 목록 | — | BLOG-001 · BREAD-001 · LOC-001 |
| B 빵 페이지네이션 | 빵 N개 생성 → GET `?page=` | (N: 11/12/13, page: 없음/2/999/abc) → (항목 수, 마지막 쪽) | ★ N=12 / 13 | BREAD-003 · BREAD-005 |
| C 검색 페이지네이션 | 같은 단어 포함 N개 | (N: 10/11, page) → 항목 수 | ★ 10 / 11 | SEARCH-004 |
| D 검색어 | GET `/search/?q=` | 정답 데이터셋 그대로 | 빈 값 · 공백만 ❓ | SEARCH-001~003 · 007 · 008 |
| E 영업 상태 | 시각 고정 → GET | (매장, 요일, 시:분) → open/closed | ★ 09:00 · 18:00 · 08:59 · 18:01 | LOC-002 |
| F 태그 | GET `/blog/tags/<x>/` | (태그) → (상태, 건수, 안내문) | 없는 태그 · 빈 태그 · 태그 없음 | BLOG-004/005/010/012 |
| G 공개 상태 | 공개 → 비공개로 전환 후 비교 | (live=1/0) → 목록 · 메뉴 · 사이트맵 · API · 검색 · 직접 주소 | ★ 전환 전후 | BLOG-008/011 · PAGE-006 · SITEMAP-002 · API-006 · SEARCH-009 |
| H 문의 제출 | POST 5개 필수 항목 | (비운 항목) → (감사/오류, 제출 수) | 항목 하나씩 비움 | FORM-002/003/004 |
| I API 필터·페이징 | GET `/api/v2/…` | (경로, 쿼리) → (상태, total_count, 첫 항목) | ★ limit 20/21 · offset 29/30 | API-001~007 |
| J 이미지 변환 | 화면의 이미지 주소 요청 | (화면, 필터) → 폭×높이 | — | PAGE-004 |

## 4. 검증 커버리지 설계 (공통 기준)

각 기능은 아래 유형 중 **해당하는 것**을 5절의 「커버리지 예시」에 넣었다. 경계가 있는 기능은 `CLAUDE.md` 8절 테스트 표준 8번에 따라 양쪽을 다 쓴다.

| 유형 | 기준 | 예 |
|---|---|---|
| 정상값 | keep.md 정답 데이터셋 | `/blog/` → 6개 |
| 경계값 | 한계 값 그 자체 | 빵 12개(1페이지 꽉 참), 영업 09:00·18:00(경계 포함), `limit=20` |
| 경계 직전·직후 | N−1, N+1 | 빵 11/13개, 08:59/18:01, `limit=21`, `offset=29/30` |
| 비정상값 | 형식이 틀린 입력 | `?page=abc`, 이메일 `abc`, `?fields=origin`, `Purpose=Other` |
| 누락값 | 비어 있는 입력·데이터 | 검색어 없음, 필수 항목 비움, 사진 없는 글, CTA 링크 없음 |
| 권한·데이터 상태 | 공개/비공개·제한·빈 목록 | 비공개 글, 제한 페이지, 글 0개, 태그만 있고 글 없음 |

## 5. 기능 체크리스트

표기: 셀 안의 `→`는 「그러면」이다. 값은 `keep.md` 실측값이다. 「표시」 열은 ★·🐞·❓·정정·NEW.

### 5.1 메뉴·공통 (NAV)

| ID · 기능명 · 목적 | 사전 조건 | 입력 → 행동 | 기대 결과(현재 동작) | 데이터(종류·구조·제약) | 커버리지 예시 · 선정 근거 | 표시 |
|---|---|---|---|---|---|---|
| **F-NAV-001** 위 메뉴 — 모든 화면으로 가는 길 | Site + 홈 + 「메뉴에 표시」 자식 | `GET /` | 메뉴 6개 Breads · Locations · Blog · Gallery · Contact Us · About(이 순서), 링크 6개 모두 200 | Page: `show_in_menus`(bool), `live`, 트리 경로 순서. fixture에 6개만 1 | 정상 6개. **상태**: 자식 1개 `show_in_menus=False` → 5개, `live=False` → 5개(근거: `navigation_tags.py:42`, 요청서 「홈과 위 메뉴로 모든 화면에 간다」) | ✔ |
| **F-NAV-002** 현재 섹션 활성 표시 | 위와 동일 | `GET /breads/` · `/blog/` | 각각 Breads만 · Blog만 `active` | 같음 | 정상 2개. **누락**: 검색·태그·404 화면은 활성 없음(`self` 없음, `navigation_tags.py:48-49`). 접두사 같은 슬러그 오탐은 현재 데이터에 없음(추정) | ◐ 정정 |
| **F-NAV-003** ☰ 모바일 메뉴 열림 | 좁은 화면 | ☰ 클릭 | 접힘 → 펼쳐짐, 메뉴 6개 | jQuery 1.12.4 + bootstrap.js 3.3.7 | 사람이 브라우저로 확인(스크린샷 남김). 자동화 어려움 | ★ 사람 확인 |
| **F-NAV-004** 로고 → 홈 | — | 로고 클릭 | 링크 `/` | — | 정상 1 | ✔ |
| **F-NAV-005** 빵 부스러기 | — | `GET /` · `/breads/` · 빵 상세 | 홈: 없음. `/breads/`: 마지막 항목 Breads. 상세: Breads › 빵 이름 | — | 정상 3 (홈은 부정 확인) | ✔ |
| **F-NAV-006** 푸터 문구 | FooterText 1건 | 아무 화면 | 「Copyright The Wagtail Bakery, 2019. All rights reserved.」 | FooterText: 짧은 CharField(`base/models.py`) | 정상 1. **누락**: FooterText 0건일 때 모양 ❓(P2에서 확인) | ✔ ❓ |
| **F-NAV-007** 없는 주소 → 404 | 운영 설정(`DEBUG=False`) | `GET /nope/` | 404 + 사이트 404 화면 | 테스트 러너는 `DEBUG=False`라 바로 확인 가능 | 정상 1. 개발 설정(`DEBUG=True`)은 Django 기술 404. 화면 `<title>`은 「404 - Page not found」가 **아닐 가능성**(7절 정정 ②) → `<h1>Page not found</h1>`로 확인 | ◐ 정정 |
| **F-NAV-008** 푸터 아이콘 3개 | 아이콘 CSS(프로젝트 직접 포함) | 홈 아래 | 링크 `github.com/wagtail/wagtail` · `twitter.com/wagtailcms` · `wagtail.org`, 글꼴 아이콘이 그려지고 글꼴 요청 200 | CSS·글꼴 파일. 클래스 `fa-github` `fa-twitter` `fa-link` | 정상 3. 그리는 것은 눈으로 확인 | ★ ISS-07 |
| **F-NAV-009** NEW 하위 메뉴 — 자식이 메뉴에 표시되면 드롭다운이 붙는다 | 현재 DB에 해당 없음 → **테스트 데이터 필요** | Breads 아래 자식 1개 `show_in_menus=True` → `GET /` | Breads 항목에 `has-submenu`, `<ul class="dropdown-menu">`에 자식 링크 | Page 자식 1개(`make_page`) | 상태 1행(자식 없음 ↔ 있음). 근거: `navigation_tags.py:20-24,44`, `tags/top_menu.html:5-8` | NEW ◐ |

### 5.2 홈 (HOME)

| ID · 기능명 · 목적 | 사전 조건 | 입력 → 행동 | 기대 결과 | 데이터 | 커버리지 예시 · 선정 근거 | 표시 |
|---|---|---|---|---|---|---|
| **F-HOME-001** 제목·소개·배경 | 홈 + 이미지 | `GET /` | 제목 「Welcome to the Wagtail Bakery!」, 소개 「A sample site designed … Wagtail Content Management System.」, 배경 이미지 | HomePage: `hero_text` `hero_cta` **필수**, 이미지 선택(`base/models.py:154-161`) | 정상 1. **누락**: 이미지 없는 홈 ❓ | ✔ |
| **F-HOME-002** CTA 링크 | CTA 링크 지정 | `GET /` | 문구 「Learn more about Wagtail」 → `/about/` | CTA 링크(페이지 FK, 선택) | 정상 1. **누락**: 링크 비움 → 문구만, 링크 없음 | ✔ |
| **F-HOME-003** 홍보 영역 | 홍보 이미지·제목·문구 | `GET /` | 제목 「Our most excellent bread」 + 이미지·문구 | RichText 홍보 문구 | 정상 1. **누락**: 셋 다 비움 → 영역 없음. 하나만 있으면 영역 표시(`home_page.html:30` ◐) | ✔ ◐ |
| **F-HOME-004** 추천 섹션 3개 | 섹션이 가리키는 부모(Breads · Locations · Blog) | `GET /` | 1번 Breads 4개(Anadama · Anpan · Appam · Arepa), 2번 Locations 3개(Hof · Reykjavik · Vik), 3번 Blog 6개 모두 | FK 3개 + 제목 3개 | 정상 3. **경계**: 자식 4/5개(1번은 4개 제한), **누락**: 섹션 비움 → 제목·항목 없음. 순서는 **트리 순서**(`/breads/`의 최초 게시일 내림차순과 다름) | ✔ 정정 |
| **F-HOME-005** NEW 홈 본문 블록 — 본문이 있을 때만 본문 영역 | 홈 body 문단 1개(실측) | `GET /` | 문단이 보임 | StreamField `body` | 정상 1. **누락**: body 비움 → `.streamfield` 영역 없음(`home_page.html:65-75` ◐) | NEW ◐ |

### 5.3 블로그 (BLOG)

| ID · 기능명 · 목적 | 사전 조건 | 입력 → 행동 | 기대 결과 | 데이터 | 커버리지 예시 · 선정 근거 | 표시 |
|---|---|---|---|---|---|---|
| **F-BLOG-001** 글 목록 게시일 **내림차순** | 글 6개 | `GET /blog/` | The Great Icelandic Baking Show(2019-03-21) · Desserts with Benefits(02-24) · Bread and Circuses(02-14) · The Joy of (Baking) Soda(02-08) · The Greatest Thing Since Sliced Bread(02-02) · Tracking Wild Yeast(01-12) | BlogPage `date_published`(null 가능, `blog/models.py:75`) | 정상 6. **경계**: 게시일 동률 2개, 게시일 NULL 글 → 순서 ❓(SQLite DESC 규칙, 추정). 근거: `order_by('-date_published')`(`:172-174`) | ✔ ❓ |
| **F-BLOG-002** 목록 카드 | — | `GET /blog/` | 제목·소개(15단어 줄임 `…`)·게시일·저자(쉼표 구분) | 저자: `BlogPeopleRelationship`(모델은 0명 허용, 관리 화면은 1명 이상) | 정상: Joy of Soda → 「Lightnin' Hopkins, Roberta Johnson」. **경계**: 소개 15단어 / 16단어. 날짜 표기는 ISO가 아닌 「March 21, 2019」 꼴 ❓ | ✔ 정정 ❓ |
| **F-BLOG-003** 태그 목록(쓰인 태그, 중복 없이 정렬) | — | `GET /blog/` | 태그 8개: baking · dessert · fermentation · fire · grain · sandwich · soda · yeast | Tag 13개 중 **글에 쓰인 8개**(나머지 pineapple · bike · economics · europe · pie는 글 없음) | 정상 8. **상태**: 비공개 글이 쓴 태그는 빠짐(라이브 글 기준, `blog/models.py:206-219` ◐) | ✔ |
| **F-BLOG-004** 태그 → 그 태그의 글 | — | `GET /blog/tags/yeast/` · `/dessert/` | yeast: 3개(Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda), 「Viewing all blog posts by yeast」. dessert: 1개 | 태그 글 순서는 **트리 순서**(정렬 지정 없음, `blog/models.py:206-210`) | 정상 2. 현재 순서 그대로 고정. 태그 화면은 `page` 문맥 없이 렌더 → `<h1>` 비고, 태그 목록·빵 부스러기·활성 메뉴 없음 ❓(7절 정정 ③) | ✔ 정정 ❓ |
| **F-BLOG-005** 없는 태그 → 안내와 함께 목록으로 | — | `GET /blog/tags/zzz/` | 302 `/blog/`, 「There are no blog posts tagged with "zzz"」 | — | 정상 1. **비정상**: 정규식 `[\w-]+`에 안 맞는 값(`a b`) → 404 예상 ❓ | ✔ ❓ |
| **F-BLOG-006** 글 0개 안내 | 글 없는 데이터 | `GET /blog/` | 「Oh, snap. Looks like we were too busy baking … Sorry.」 | `empty_site` | **누락** 1 | ✔ |
| **F-BLOG-007** 글 화면 | — | `GET` 글 상세 | 제목·소개·저자(사진+이름)·게시일·본문·태그 링크. 예: The Great Icelandic Baking Show → 저자 Lightnin' Hopkins, 2019-03-21, 태그 grain · fermentation | People: 이름·직책·(사진 선택) | 정상 1. **누락**: 저자 사진 없음 ❓ | ✔ |
| **F-BLOG-008** 비공개 글은 목록·태그에서 제외 | 글 1개 `live=False` | `GET /blog/` · 그 글의 태그 화면 | 목록 5개, 태그 화면에서도 빠짐 | `make_blog_post(live=False)` | **권한·상태**: 공개 ↔ 비공개 전후 비교(묶음 G) | ✔ |
| **F-BLOG-009** 부제·큰 사진, 사진 없으면 제목만 | — | `GET` 글 상세 | 사진 있음: 1920×600 위에 제목·부제. 없음: 제목만(부제 있으면 부제도) | 이미지 선택 | 정상 1 + **누락** 1 | ✔ |
| **F-BLOG-010** `/blog/tags/`(태그 없이) → 안내 없이 목록 | — | `GET /blog/tags/` | 302 `/blog/`, 안내 없음 | — | **누락** 1. 5번과 차이(안내 있음/없음)가 핵심 | ✔ |
| **F-BLOG-011** 비공개 글 직접 주소 → 404 | 글 `live=False` | `GET` 그 글 주소 | 404 | — | **권한·상태** 1. F-PAGE-006으로 일반화 | ✔ |
| **F-BLOG-012** NEW 글은 없고 태그만 있는 주소 | 태그 13개 중 5개는 글 0개 | `GET /blog/tags/pie/` | **200**, 「Viewing all blog posts by pie」와 「Oh, snap…」이 함께 | Tag: 글 연결 0 | 정상 1(pineapple · bike · economics · europe · pie 중 택). 없는 태그(302)와 구분이 핵심. 근거: `blog/models.py:186,193-198` ◐ | NEW ◐ |
| **F-BLOG-013** NEW 태그 링크 형식 | — | 목록·글 화면의 태그 링크 href 추출 → 요청 | href는 `/blog/tags/yeast`(끝 슬래시 없음) → 301 → `/blog/tags/yeast/`(200) | `APPEND_SLASH` 기본 | 정상 1. 링크 정합성(목록·글 화면 양쪽). 근거: `blog/models.py:118-122` ◐ | NEW ◐ 🐞 |

### 5.4 빵 (BREAD)

| ID · 기능명 · 목적 | 사전 조건 | 입력 → 행동 | 기대 결과 | 데이터 | 커버리지 예시 · 선정 근거 | 표시 |
|---|---|---|---|---|---|---|
| **F-BREAD-001** 목록 최초 게시일 **내림차순** | 빵 11개 | `GET /breads/` | Bolani · Black bread · Bhakri · Bazin · Bammy · Baguette · Bagel · Arepa · Appam · Anpan · Anadama | `first_published_at`(빵마다 ≈49ms 간격, fixture) | 정상 11. **경계**: Factory 빵은 `first_published_at`을 **고유하게 지정**(null이면 순서 불안정, `breads/models.py:183-184`) | ✔ |
| **F-BREAD-002** 목록 카드 — 원산지·종류가 보인다 | — | `GET /breads/` | Bolani: Afghanistan · Flatbread. Bhakri: 「India / Pakistan」(두 줄) · Unleavened Flatbread. Baguette: France · Yeast bread | Country 25 · BreadType 18 | 정상 3. **누락**: 원산지·종류 비어 있는 빵 → 그 줄 없음. 요청서 「빵마다 원산지와 종류가 보인다」 | ✔ |
| **F-BREAD-003** 12개씩 나뉘고 이동 | — | `GET /breads/?page=N` | 11개 → 1쪽 11개. 12개 → 1쪽 12개. 13개 → 1쪽 12 + 2쪽 1 | `make_bread` N개 | ★ **경계**: 11/12/13개. **비정상**: `page=999` → 마지막 쪽, `abc` → 첫 쪽(`breads/models.py:195-204`). `0`·`-1` → 마지막 쪽 ❓ | ✔ ❓ |
| **F-BREAD-004** 빵 화면 | — | `GET` 빵 상세 | 제목·소개·본문·사진·원산지·종류·재료. Baguette → France · Yeast bread · 재료 없음 | Ingredient 5개는 있으나 **어느 빵에도 연결 안 됨**(실측) | 정상 1. **상태**: 재료를 연결한 빵(Factory) → 재료 이름 목록 | ✔ |
| **F-BREAD-005** NEW 이동 막대 표시 조건·링크 모양 | 빵 1/2/13개 | `GET /breads/` | 표시 조건이 **빵 개수 > 1**(`paginator.count > 1`, 작성자 확인 ✔). 빵 2개면 1쪽이어도 막대가 보임. 번호 링크 `?page=&page=N`, 이전·다음 `?page=N`, 현재 쪽 `active` | — | **경계**: 1개(막대 없음) / 2개(있음). 어색한 링크 모양은 현재 값 그대로 고정 | NEW ✔ 🐞 |

### 5.5 매장 (LOC)

| ID · 기능명 · 목적 | 사전 조건 | 입력 → 행동 | 기대 결과 | 데이터 | 커버리지 예시 · 선정 근거 | 표시 |
|---|---|---|---|---|---|---|
| **F-LOC-001** 목록 제목순 | 매장 6개 | `GET /locations/` | Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik | `order_by('title')`(`locations/models.py:116-119`) | 정상 6. DB 정렬 규칙 의존(`Höfn`이 `Hof` 뒤) — 다른 DB로 바꾸면 달라질 수 있음(추정) | ✔ |
| **F-LOC-002** ★ 영업 중/종료 문구 | 시각 고정(`frozen_now`) | 매장 화면 | 영업 중 「This location is currently open」, 아니면 「Sorry, this location is currently closed」 | `LocationOperatingHours`: day(`MON`~`SUN`, `TUES` `THUR` 포함) · 시각 2개(null 가능) · `closed`(기본값 없음) | **경계**: Reykjavik 월 09:00·18:00 → 영업(포함), 08:59·18:01 → 종료. 일요일 12:00 → 종료. **🐞 현재 동작 고정**: 화·목은 영업시간 안이어도 항상 closed(코드 `TUE`·`THU` vs DB `TUES`·`THUR`, `:185-197`). 월·수·금 10:00 → 영업 | ★ 🐞 ✔ |
| **F-LOC-003** 요일별 영업시간 · 휴무는 「Closed」 | — | `GET` 매장 상세 | Reykjavik: MON 09:00–18:00 · TUES 09:00–20:00 · WED 06:00–18:00 · THUR 09:00–22:00 · FRI 09:00–18:00 · SAT 09:00–13:00 · SUN Closed. Vik: FRI Closed, SUN 09:00–12:00 | 42행(6곳 × 7일) | 정상 2. **누락**: 영업시간 행이 없는 매장 → 「Opening hours」 영역 없음. 표기 형식은 「9 a.m. - noon」 꼴 ❓ | ✔ 정정 ❓ |
| **F-LOC-004** 주소와 지도 | 지도 키 설정 | `GET` 매장 상세 | Reykjavik: 위도 64.144018, 경도 -21.950953 · 주소는 줄바꿈 그대로. Akranes: 위도 64.3214253 | `lat_long` 정규식 + 최대 36자(`locations/models.py:146-157`) | 정상 2. 쉼표 뒤 공백 없는 입력도 분리. 지도 그림은 사람 확인 | ✔ |
| **F-LOC-005** 목록 카드 | — | `GET /locations/` | 사진(660×270) · 이름 · 주소 · 「Map」 링크 `google.com/maps/?q=<위도,경도>` | — | 정상 1(Reykjavik: `?q=64.144018, -21.950953`) | ✔ |
| **F-LOC-006** NEW 매장 화면의 히어로·소개·본문 블록 | — | `GET` 매장 상세 | 히어로 1920×600, 소개, 본문 블록(Hof·Vik·Selfoss: 문단→제목→문단) 순서대로 | StreamField | 정상 1(Hof). 근거: `location_page.html:14-31,37-39,82` ◐ | NEW ◐ |

### 5.6 갤러리 · 일반 페이지 (GALLERY · PAGE)

| ID · 기능명 · 목적 | 사전 조건 | 입력 → 행동 | 기대 결과 | 데이터 | 커버리지 예시 · 선정 근거 | 표시 |
|---|---|---|---|---|---|---|
| **F-GALLERY-001** 컬렉션의 이미지 | 갤러리 → 컬렉션 「Bakeries」(id 2) | `GET /gallery/` | 이미지 11장, 썸네일(285×200)과 제목 | 컬렉션 FK(null 허용, `base/models.py:309-316`) | 정상 1. **누락**: 컬렉션 없음 → 이미지 0. **상태**: 하위 컬렉션·다른 컬렉션 이미지는 안 나옴(직속만) ◐ | ✔ ◐ |
| **F-PAGE-001** 일반 페이지 | — | `GET /about/` | 200, 제목 About, 본문 블록 | StandardPage `body` | 정상 1 | ✔ |
| **F-PAGE-002** 본문 블록 5종 | 블록별 데이터 | `GET` 해당 페이지 | 제목 H2·H3·H4 → `<h2>`·`<h3>`·`<h4>`. 크기 비움 → 출력 없음. 이미지 → 600×600+「캡션 - 출처」. 인용 → 인용문+이름. 임베드. 문단 | 블록 5종(`base/blocks.py:22-67`). **DB에는 임베드 사용 데이터가 없음** → Factory 필요. 문단 래퍼 클래스는 올리면 `w-block-paragraph_block`이 추가됨(허용 차이) | 블록별 1행(파라미터화 J). **누락**: 제목 크기 빈 값 | ✔ ◐ |
| **F-PAGE-003** `<title>`·description | — | 페이지·검색·404 | 일반: 「Wagtail demo bakery <제목>」 꼴 | `head.html:11-23` | 일반 페이지만 확정. **검색·404 제목은 keep.md 값과 다를 가능성**(7절 ②) → P2 스냅샷으로 확정 | ❓ 정정 |
| **F-PAGE-004** ★ 이미지 변환 | `temp_media_root` | 화면의 이미지 주소 요청 | 홈 1920×600 · 빵 180×180 · 블로그 850×450 · 매장 660×270 · 갤러리 285×200 · 저자 50×50, 모두 200 | 이미지 37개(**전부 JPEG** ✔), 원본 파일 필요. Rendition 개수는 비교 제외(요청 때 늘어남 54→56) | 묶음 J. 테스트 러너는 `DEBUG=False`라 `/media/` 주소가 없음 → 파일 직접 확인 또는 라이브 서버 테스트 ◐ | ★ ✔ |
| **F-PAGE-005** ★ 정적 파일 | — | 홈이 가리키는 CSS 7 · JS 2 · 글꼴 요청 | 모두 200, 알맞은 형식 | — | 정상 1. 위 `DEBUG` 사정 동일 | ★ ◐ |
| **F-PAGE-006** NEW 비공개·제한 페이지 | 데이터 필요(현재 비공개·제한 0건 ✔) | 비공개로 바꾼 빵·매장·일반 페이지 직접 주소. 암호·로그인 제한 페이지 | 비공개 → 404. 제한 → 로그인·암호 화면으로 302 ❓ | `live=False` Factory, `PageViewRestriction` | **권한·상태**: BLOG-011의 일반화. 제한 페이지의 리다이렉트 대상은 ❓ | NEW ◐ ❓ |
| **F-PAGE-007** NEW 끝 슬래시 없는 주소 | — | `GET /breads` · `/search?q=bread` | 301 → `/breads/` · `/search/?q=bread`(쿼리 유지) → 200 | `APPEND_SLASH` | 정상 2. 헤더 검색창이 `/search`(슬래시 없음)로 보내는 이유(`includes/header.html:15`) | NEW ◐ |

### 5.7 검색 (SEARCH, DB 검색)

| ID · 기능명 · 목적 | 사전 조건 | 입력 → 행동 | 기대 결과 | 데이터 | 커버리지 예시 · 선정 근거 | 표시 |
|---|---|---|---|---|---|---|
| **F-SEARCH-001** ★ 검색 결과 | 검색 인덱스(`update_index`) | `GET /search/?q=bread` | **6건**: Bagel · Black bread · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread. 「You searched for “bread”」. 종류 표시: 글 「Blog post:」, 매장 「Location:」, 빵 「Bread」 | 색인 72행(Page 31 + Image 37 + People 4) | 정상 4: `sourdough` → 1, `Iceland` → 7, `baguette` → 1. 결과 순서는 관련도가 아니라 **페이지 트리 순서**(추정). ★ 새 판에서 `bread`가 5건(Bagel 누락)이 되는 문제(ISS-10) | ★ ✔ |
| **F-SEARCH-002** 결과 없음 | — | `?q=zzzzqq` | 0건, 「No results found」(이 경우 검색어는 화면에 안 나옴, `search_results.html:14-34` ✔) | — | 정상 1 | ✔ |
| **F-SEARCH-003** 검색어 비어 있음 | — | `GET /search/` · `?q=` | 200, 「You didn’t search for anything!」 | — | **누락** 1. **경계**: 공백만 `?q=%20`은 truthy라 검색·기록됨 ❓ 🐞(`search/views.py:16-18`) | ✔ ❓ |
| **F-SEARCH-004** 10개씩, 잘못된 페이지 번호 | 결과 N개 | `?q=…&page=` | 10개 → 1쪽, 11개 → 10 + 1. `999` → 마지막 쪽, `abc` → 첫 쪽(`search/views.py:46-54`) | 결과 10개 초과 검색어가 현재 데이터에 없음(`Iceland` 7건) → 고유 단어 Factory | ★ **경계**: 10 / 11개(묶음 C). **🐞** 화면에 쪽 이동 링크가 없다(`pagination.html` 미사용) — `?page=2` 직접 입력으로만 감 | ✔ 정정 🐞 |
| **F-SEARCH-005** 위쪽 검색창 | — | 검색창에 `bread` 입력 → 전송 | `/search?q=bread` → 301 → 결과 화면 | **검색창에 제출 버튼이 없다**(돋보기는 `<a href="#">`, Enter로만 전송, `header.html:15-19` ✔) | 정상 1. 클라이언트 `follow` 필요 | ✔ 정정 🐞 |
| **F-SEARCH-006** 검색어 기록 | 테스트 DB에서만 | `?q=bread` | 그 검색어 조회수 +1. 검색어 없이 → 기록 불변. **`Bread` · `bread ` · `BREAD`는 소문자·공백 정리 후 한 줄로 합산** ◐ | Query + QueryDailyHits. 원본 3건(chocolate · london · circus) | **상태**: 기록은 검색 요청의 부작용이므로 **전후 차이**로 검증(절대 개수 금지). 결과 0건이어도 기록됨 ◐ | ✔ ◐ |
| **F-SEARCH-007** NEW 검색 파라미터 이름 | — | `?query=bread` | 200, 결과 0, 「You didn’t search for anything!」, **기록 없음**(`query`는 무시됨) | — | 정상 1. 요청 문구의 `?query=` 정정용(`search/views.py:15` ✔) | NEW ✔ 🐞 |
| **F-SEARCH-008** NEW 검색어 HTML 이스케이프 | 결과가 있는 검색어 | `?q=<b>bread</b>` 등 | 화면에 `&lt;b&gt;` 로 표시, 원문 태그가 그대로 나오지 않음(`search_results.html:15`) | — | 결과가 **있는** 검색어로 확인(0건이면 검색어가 안 나옴 ✔). 부분 문자열 비교 | NEW ◐ |
| **F-SEARCH-009** NEW 비공개 페이지는 검색에서 제외 | 빵 1개 `live=False` | 그 빵 제목 검색 | 0건 | `make_bread(live=False)` | **권한·상태** 묶음 G. 근거 `search/views.py:26,29,32,36`(`.live()`) | NEW ◐ |

### 5.8 문의 (FORM, 감사 화면까지)

| ID · 기능명 · 목적 | 사전 조건 | 입력 → 행동 | 기대 결과 | 데이터 | 커버리지 예시 · 선정 근거 | 표시 |
|---|---|---|---|---|---|---|
| **F-FORM-001** 폼 항목 · 필수 표시 | — | `GET /contact-us/` | 5개: Subject · Your Name · Your Email · Purpose(드롭다운 Comment, Question, Feedback) · Body, 모두 필수(`*`) | FormField 5개 | 정상 1 | ✔ |
| **F-FORM-002** ★ 보내면 감사 화면 | 필수 5개 값 | `POST` | 「Thanks! We've received your message and will get back to you shortly.」(같은 주소가 감사 화면을 직접 그림, 200) | Purpose: 선택지 3개 중 하나 | 정상 1(묶음 H) | ★ ✔ |
| **F-FORM-003** 필수 비움 → 오류, 감사 화면 아님 | — | `POST`(항목 하나 비움) | 200, 폼 재표시, 제출 안 됨. **화면에 오류 문구가 그려지는 것은 Subject뿐**(`form_page.html:28-35` ✔). 다른 항목 오류는 화면에 안 보일 수 있음 | — | **누락**: 5개를 하나씩 비움(5행). **비정상**: 이메일 `abc`, Purpose `Other`(목록 밖) → 서버 오류. **정답은 「감사 화면 아님 · 저장 안 됨」**, 오류 문구는 Subject만 확인 | ✔ 정정 🐞 |
| **F-FORM-004** ★ 제출이 DB에 저장 | 테스트 DB | 유효 `POST` | 제출 +1, 저장 값이 보낸 값과 같음, 보낸 페이지는 Contact Us. 무효 → 제출 수 그대로 | FormSubmission(JSON `form_data`) | **상태**: 전후 차이. 현재 DB 제출 1건 | ★ ✔ |
| **F-FORM-005** NEW 폼 기본값·도움말 | — | `GET /contact-us/` | Your Email 기본값 `you@example.com`, Body 도움말 「What's on your mind?」(`<p class="help">`), Purpose 3개 선택지 | DB `base_formfield`(실측) | 정상 1. 새 판에서 이메일 입력에 `maxlength="320"`이 추가됨(허용 차이) | NEW ✔ |
| **F-FORM-006** NEW 토큰 없는 POST 거부(CSRF) | 클라이언트가 CSRF 검사를 켬 | 토큰 없이 `POST` | **403**, 제출 저장 0건 | `{% csrf_token %}`(`form_page.html:27`) + `CsrfViewMiddleware`(`settings/base.py:82`) | 정상 1: 올바른 토큰 → 감사 화면. 잘못된 토큰 → 403 | NEW ◐ |
| **F-FORM-007** NEW 입력 HTML 이스케이프 | 오류로 폼 재표시 | Subject에 `<script>x</script>`, 다른 항목은 비움 → `POST` | 재표시된 값이 `&lt;script&gt;`로 출력 | — | 따옴표 `"`가 속성 값에서 이스케이프되는지 ❓. 안내문(`help_text`)은 `|safe`라 그대로 출력(편집자 입력, 현재 동작 고정) | NEW ◐ 🐞 |

### 5.9 사이트맵 (SITEMAP)

| ID · 기능명 · 목적 | 사전 조건 | 입력 → 행동 | 기대 결과 | 데이터 | 커버리지 예시 · 선정 근거 | 표시 |
|---|---|---|---|---|---|---|
| **F-SITEMAP-001** `/sitemap.xml` | 공개 페이지 | `GET /sitemap.xml` | 200, XML, 공개 페이지 주소 포함 | 응답 2,817바이트는 참고값 | 정상 1 | ✔ |
| **F-SITEMAP-002** NEW 주소 수·호스트·비공개 제외 | — | `GET /sitemap.xml` | `<url>` 30개(공개 31 − 루트 1), `<loc>`은 Site 호스트(`http://127.0.0.1:8000/…`, 요청 호스트가 아닌 Site 기준 ❓). 비공개로 바꾼 페이지는 빠짐 | `.live().public()` | **상태**: 전환 전후(묶음 G). 제한 페이지 제외 ❓ | NEW ◐ ❓ |

### 5.10 외부 연동 API (API)

| ID · 기능명 · 목적 | 사전 조건 | 입력 → 행동 | 기대 결과 | 데이터 | 커버리지 예시 · 선정 근거 | 표시 |
|---|---|---|---|---|---|---|
| **F-API-001** ★ 페이지 목록 응답 | 인증 없이 공개 조회(`api.py`에 인증·권한 없음 ✔) | `GET /api/v2/pages/` | `meta.total_count` 30. 각 항목 키 `id` · `meta` · `title`만, `meta` 키 `type` `detail_url` `html_url` `slug` `first_published_at` `locale`. 첫 항목: id 60, `base.HomePage`, slug `home`, 「Welcome to the Wagtail Bakery!」, locale `en` | 모델에 `api_fields` 없음 → 노출 필드 최소. `detail_url`은 요청 호스트 기준 | 정상 1. 가변 필드(생성 시각 등)는 비교에서 뺄 목록을 정한다 | ★ ✔ |
| **F-API-002** 상세 응답 | — | `GET /api/v2/pages/60/` | 홈 상세(P2 스냅샷으로 고정). 없는 id → 404 JSON | — | 정상 1 + **비정상**: 없는 id · `abc` | ✔ |
| **F-API-003** 필터 | — | `?type=blog.BlogPage&limit=2` → total 6. `?type=breads.BreadPage` → 11. `?fields=origin` → **400** 「unknown fields: origin」. `?order=-id&limit=3` | 위와 같음. `?search=` `?child_of=` `?slug=` `/find/?html_path=` 도 열려 있음(P2에서 기록) | — | **비정상**: 알 수 없는 쿼리·필드 → 400. 오류 문구까지 고정할지는 결정 필요(10절) | ✔ |
| **F-API-004** 이미지·문서 | — | `GET /api/v2/images/` · `/documents/` | 이미지 total 37, 문서 0, 항목 키 `id` `meta` `title`. 없는 id → 404 「No Image matches the given query.」 | 이미지 37 | 정상 3 | ✔ |
| **F-API-005** NEW 페이징·상한 | 기본 limit 20(`WAGTAILAPI_LIMIT_MAX` 미설정) | `?limit=20/21`, `?offset=29/30`, `?limit=-1`, `?limit=abc` | `/api/v2/pages/`는 items 20개 + total 30. `limit=21` → 400 「limit cannot be higher than 20」 ❓. `offset=29` → 1개, `30` → 0개. 음수·문자 → 400 | — | ★ **경계**: 20/21, 29/30. 문구는 P2에서 실측 후 고정(Wagtail 내장, 추정) | NEW ❓ |
| **F-API-006** NEW 비공개·루트 제외 | 글 1개 `live=False` | `GET /api/v2/pages/` · 그 id 상세 | 목록 total 30 → 29, 상세 404. 루트는 목록에 안 나옴(DB 31 − 루트 1 = 30) | `make_blog_post(live=False)` | **권한·상태** 묶음 G. 화면(`/blog/` 6)과 API(`type=blog.BlogPage` 6) **개수 일치** 확인 | NEW ◐ |
| **F-API-007** NEW 읽기 전용 | — | `POST /api/v2/pages/` | 405 ❓ | — | **비정상**: PUT·DELETE도 ❓. Wagtail 내장(추정) | NEW ❓ |

### 5.11 데이터 (DATA)

| ID · 기능명 · 목적 | 사전 조건 | 입력 → 행동 | 기대 결과 | 데이터 | 커버리지 예시 · 선정 근거 | 표시 |
|---|---|---|---|---|---|---|
| **F-DATA-001** ★ 페이지·이미지가 그대로 | **복사본 DB**(기준점) | 개수 조회 | 페이지 31(공개 31): Root 1 · HomePage 1 · BreadsIndexPage 1 · BreadPage 11 · LocationsIndexPage 1 · LocationPage 6 · BlogIndexPage 1 · BlogPage 6 · GalleryPage 1 · FormPage 1 · StandardPage 1. 이미지 37, 문서 0, 「Bakeries」 11 | 기준점에서 DB 파일 해시 기록 | 올린 뒤 같은 값. 시험 이관에서 31 · 31 · 37 확인(✔ `gap.md`) | ★ ✔ |
| **F-DATA-002** ★ 다른 DB 데이터가 그대로 | 복사본 DB | 개수 조회 | People 4 · 푸터 문구 1 · 빵 종류 18 · 원산지 25 · 재료 5 · 태그 13 · 컬렉션 4 · 문의 제출 1 · **검색어 3**(chocolate · london · circus, 2019년 기록). Rendition은 비교 제외 | 시험 이관에서 검색어 3건이 소실됨(ISS-11) | 이관 뒤에도 3건. 테스트용 기록은 따로 센다 | ★ ✔ |

## 6. 연계 동작 (여러 화면·기능에 걸친 흐름)

연계 시나리오는 기능이 아니라 **기능 여럿을 한 흐름으로 묶은 검증**이다. ID는 `FLOW-NN`(기능 ID 규칙과 구분)이고, 나중에 한 테스트가 여러 기능 ID를 가리킨다(다대다 매핑).

| 흐름 | 순서와 기대 | 관련 기능 | 근거 | 수준 |
|---|---|---|---|---|
| FLOW-01 문의 제출 → 저장 → 감사 | 유효 POST → FormSubmission +1(JSON `form_data`) → 같은 주소가 감사 화면(200, 리다이렉트 없음) → 개발 설정은 메일 콘솔 출력. 무효 → 200 폼 재표시, 저장 0 | FORM-002/003/004/006 | `wagtail/contrib/forms/models.py`, DB 제출 1건 | ◐ |
| FLOW-02 검색 → 검색어 기록 | `q` 있는 요청마다 `Query.get(정규화).add_hit()`. 결과 0건이어도 기록(`if search_query:` 안) | SEARCH-001/002/006 | `search/views.py:16-41` | ◐ |
| FLOW-03 블로그 태그 → 목록 | 글 화면 태그 링크(`/blog/tags/<slug>`) → 301 → 슬래시 주소 → 그 태그의 라이브 글만 | BLOG-003/004/007/012/013 | `blog/models.py:109-123,206-219` | ◐ |
| FLOW-04 공개 상태 → 모든 곳에서 같이 빠짐 | 글을 비공개로 → 목록 · 메뉴 · 사이트맵 · API · 검색 · 직접 주소(404) 모두에서 사라짐 | BLOG-008/011 · NAV-001 · SITEMAP-002 · API-006 · SEARCH-009 · PAGE-006 | `.live()` 필터들(`navigation_tags.py:42`, `search/views.py:26-36`, 사이트맵 `.live().public()`) | ◐ |
| FLOW-05 API ↔ 화면 개수 일치 | `?type=breads.BreadPage` 11 = `/breads/` 11, `blog.BlogPage` 6 = `/blog/` 6, `locations.LocationPage` 6 = `/locations/` 6 | API-003/006 · BREAD-001 · BLOG-001 · LOC-001 | 실측값 + 같은 `live` 조건 | ✔ |
| FLOW-06 홈 추천 ↔ 하위 페이지 | 섹션이 가리키는 부모의 라이브 자식 앞 N개. 부모를 비공개로 하면 항목이 비고 제목만 남음 ❓ | HOME-004 · BREAD-001 · LOC-001 · BLOG-001 | `home_page.html:40-43`, `breads/models.py:189-190` | ◐ ❓ |
| FLOW-07 메뉴 활성 ↔ 현재 페이지 | `url_path.startswith` → 빵 상세에서도 Breads 활성, 검색·태그·404에서는 활성 없음 | NAV-002 · BREAD-004 · BLOG-004 · SEARCH-001 | `navigation_tags.py:48-49` | ◐ |
| FLOW-08 갤러리 ↔ 컬렉션 | 갤러리는 컬렉션 직속 이미지만(id 2 「Bakeries」 11장). 이미지를 다른 컬렉션으로 옮기면 사라짐 | GALLERY-001 · PAGE-004 | `gallery_tags.py:11` | ◐ |
| FLOW-09 이미지 → 화면 → 변환 파일 | 화면의 이미지 주소 → 원본 파일 있음 → 변환 폭×높이 | PAGE-004 · HOME-001 · BLOG-009 · LOC-005 | 이미지 37, 파일 필요 | ✔ |

## 7. keep.md와 다를 가능성 (정정 후보) — **keep.md는 고치지 않았다**

코드 읽기로는 확인했지만 화면 출력 실측이 없어서, P2에서 복사본 DB로 실제 렌더를 본 뒤 `keep.md` 문구를 확정한다. 확정 전에는 고치지 않는다.

| # | 기능 | 정정 후보 | 근거 | 수준 |
|---|---|---|---|---|
| ① | F-FORM-003 | 오류 문구가 보이는 것은 **Subject뿐**. 정답은 「감사 화면 아님·저장 안 됨」 | `form_page.html:28-35` | ◐ (작성자 확인) |
| ② | F-PAGE-003 · F-NAV-007 | 검색·404 화면의 `<title>`이 keep.md 값(「Search」 「404 - Page not found」)이 **아닐 가능성**. `{% block title %}`이 `{% include "includes/head.html" %}` 안에 있어 하위 템플릿이 덮지 못함(include는 상속에 참여하지 않음). 404는 `<h1>`으로 확인 | `base.html:3-5`, `head.html:11-22`, `search_results.html:4` | ? |
| ③ | F-BLOG-004 | 태그 화면은 `page` 문맥 없이 렌더 → `<h1>` 비고, 태그 목록·빵 부스러기·활성 메뉴 없음 | `blog/models.py:194-198` | ◐ |
| ④ | F-NAV-002 | 활성 표시는 `self`가 있을 때만. `/search/`·태그·404는 활성 없음 | `navigation_tags.py:48-49` | ◐ |
| ⑤ | F-SEARCH-004 | 쪽 이동 링크가 화면에 없음 | `search_results.html` | ◐ (작성자 확인) |
| ⑥ | F-SEARCH-005 | 검색창에 제출 버튼 없음, 301 거침 | `header.html:15-19` | ✔ (작성자 확인) |
| ⑦ | F-BLOG-002 · 007 · F-LOC-003 | 날짜·시간 표시 형식이 ISO가 아님(「March 21, 2019」 「9 a.m. - noon」). Django 6.1에서 형식 설정이 바뀌는지 미확인 | `blog_page.html:28`, `location_page.html:45-55` | ? |
| ⑧ | F-HOME-004 | 모델 도움말은 「섹션 1·2는 3개까지」인데 템플릿은 섹션 1에 4개 | `base/models.py:214,230,246`, `home_page.html:43,83,108` | ◐ |
| ⑨ | **요청서 문구** | `?query=` → 실제는 `?q=` | `search/views.py:15` | ✔ |
| ⑩ | **keep.md 개수** | 「56개」가 아니라 **55개**(작성자 오기). 도메인별: NAV 8 · HOME 4 · BLOG 11 · BREAD 4 · LOC 5 · GALLERY 1 · PAGE 5 · SEARCH 6 · FORM 4 · SITEMAP 1 · API 4 · DATA 2 | `grep` 실측 | ✔ |

## 8. 의심 버그 · 확인되지 않은 동작 (별도 표시)

현재 동작을 그대로 고정하고 올리는 중에 고치지 않는다. 고칠지는 사용자가 따로 정한다.

| # | 내용 | 영향 기능 | 근거 | 수준 |
|---|---|---|---|---|
| 🐞1 | 화·목 영업 판정: 코드 `TUE`·`THU` vs DB `TUES`·`THUR` → **항상 closed** | LOC-002 | `locations/models.py:188,190`, `choices.py` | ✔ |
| 🐞2 | `is_open()`이 `closed`를 보지 않고, 같은 요일 행이 둘이면 `.get()`이 500. 현재 DB에서는 발현 안 함 | LOC-002 | `locations/models.py:189-197` | ◐ |
| 🐞3 | 검색 결과에 쪽 이동 링크 없음 | SEARCH-004 | `search_results.html` | ✔ |
| 🐞4 | 빵 이동 막대 조건이 쪽 수가 아니라 빵 개수. 링크 `?page=&page=N` | BREAD-005 | `breads_index_page.html:41` | ✔ |
| 🐞5 | 검색창에 제출 버튼 없음(Enter만) | SEARCH-005 | `header.html:15-19` | ✔ |
| 🐞6 | 공백만 검색어 `?q=%20` → truthy라 검색·기록 | SEARCH-003/006 | `search/views.py:16-18` | ◐ ❓ |
| 🐞7 | 검색 요청(GET)이 DB에 기록을 씀 → 반복 요청으로 무한 증가 | SEARCH-006 | `search/views.py:38-41` | ◐ |
| 🐞8 | 폼 오류는 Subject만 그려짐 | FORM-003 | `form_page.html:28-35` | ✔ |
| 🐞9 | 태그 링크가 슬래시 없는 주소 → 301 | BLOG-013 | `blog/models.py:118-122` | ◐ |
| 🐞10 | 홈 본문·검색 설명·폼 도움말이 `|safe`(편집자 입력이 그대로 출력) | HOME-003 · SEARCH-001 · FORM-007 | `home_page.html:34`, `search_results.html:29`, `form_page.html:45` | ◐ |
| ❓11 | `is_open`이 naive `datetime.now()`(OS 시각) — `TIME_ZONE='UTC'`와 무관. Windows에서 어긋날 수 있음 | LOC-002 | `locations/models.py:186` | ? |
| ❓12 | 태그 글 순서는 정렬 지정 없음(트리 순서) | BLOG-004 | `blog/models.py:206-210` | ◐ |
| ❓13 | 폼 페이지의 `page.intro`는 FormPage에 없는 필드(항상 비어 숨김), 갤러리 태그 끝 `{{ image.title }}`은 항상 빈 값 | FORM · GALLERY | `form_page.html:10-12`, `tags/gallery.html:11` | ◐ |
| ❓14 | 검색 결과 종류 표시가 블로그·매장 외에는 모두 「Bread」 | SEARCH-001 | `search_results.html:20-29` | ◐ |

**설정·배포 참고 (체크리스트 아님, 판 올리기와 별개).** 값은 적지 않고 위치만 적는다.

| 항목 | 현황 | 근거 |
|---|---|---|
| 비밀값 하드코딩 | `SECRET_KEY`와 지도 키가 `settings/base.py:23,176`에 있음(원본 공개 값) | 위치만 |
| 기본 설정 모듈 | `manage.py:11`·`wsgi.py:18` 둘 다 `settings.dev`가 기본(DEBUG=True, ALLOWED_HOSTS=`*`) | ◐ |
| 디버그 툴바 | `urls.py:25`가 DEBUG와 무관하게 `/__debug__/`를 등록, 판 올리기에서 import 실패 요인 | ◐ |
| 운영 설정 | `ALLOWED_HOSTS` 기본 `*`, 쿠키·HTTPS·HSTS 설정 없음 | `production.py:39` ◐ |
| 올리면 보안 동작이 바뀔 곳 | CSRF·이스케이프·API 오류 문구·폼 검증 — **릴리스 노트를 읽지 않아 전부 추정**(`CLAUDE.md` 13절 「읽지 않은 것」) | ? |

## 9. 기능–코드–테스트 매핑 스텁 (`tests/features.yaml`로 확장)

테스트는 아직 만들지 않았다. 아래는 확장 구조의 뼈대다. 필드: 기능 ID · 주 코드 · 템플릿 · 데이터 의존 · 예정 TYPE · 파라미터화 묶음 · 공용 여부.

| 기능 ID | 주 코드 | 템플릿 | 데이터 의존 | 예정 TYPE | 묶음 | 공용 |
|---|---|---|---|---|---|---|
| NAV-001~009 | `base/templatetags/navigation_tags.py` | `includes/header.html` `tags/top_menu*.html` `includes/footer.html` | baseline | FUNC · REG | — | **공용**(모든 화면이 씀) |
| HOME-001~005 | `base/models.py`(HomePage) | `base/home_page.html` | baseline · empty_site | FUNC · REG | — | — |
| BLOG-001~013 | `blog/models.py` | `blog/*` | baseline · make_blog_post | FUNC · REG | A · F · G | — |
| BREAD-001~005 | `breads/models.py` | `breads/*` `includes/pagination.html` | baseline · make_bread | FUNC · REG | A · B | — |
| LOC-001~006 | `locations/models.py` `choices.py` | `locations/*` | baseline · frozen_now · make_location | FUNC · REG | A · E | — |
| GALLERY-001 · PAGE-001~007 | `base/models.py` `base/blocks.py` | `blocks/*` `tags/gallery.html` `404.html` | baseline · temp_media_root | FUNC · REG | G · J | `blocks/*`는 **공용** |
| SEARCH-001~009 | `search/views.py` | `search/search_results.html` | baseline(+update_index) | FUNC · REG | C · D · G | — |
| FORM-001~007 | `base/models.py`(FormPage) | `base/form_page.html` | baseline · submit_contact | FUNC · REG | H | — |
| SITEMAP-001~002 | `urls.py`(sitemaps) | — | baseline | FUNC · REG | G | **공용**(urls) |
| API-001~007 | `api.py` | — | baseline · make_blog_post | INT · REG | G · I | **공용**(`api.py`는 엔드포인트 전체) |
| DATA-001~002 | `*/migrations/*` fixture | — | 복사본 DB | REG | — | **공용**(DB 전체) |

「공용」 판정(전부 실행): 베이스 템플릿·`settings/*`·`urls.py`·`api.py`·`requirements/*`·`*/migrations/*`·매핑에 없는 파일(`CLAUDE.md` 11절).

## 10. 최종 검토

| 검토 | 결과 |
|---|---|
| 기능 누락 | keep.md 55개 **전부 포함**(NAV 8 · HOME 4 · BLOG 11 · BREAD 4 · LOC 5 · GALLERY 1 · PAGE 5 · SEARCH 6 · FORM 4 · SITEMAP 1 · API 4 · DATA 2). 요청서 8가지 모두 대응 기능 있음. 새 기능 18개 추가 → **73개** |
| 중복 | 서브에이전트 후보 중 **3개를 합침**(SEARCH 검색어 정규화 → SEARCH-006, GALLERY 경계 → GALLERY-001, 보안 F-PAGE-S02 메뉴 비공개 → NAV-001 상태 행). BLOG-011 ↔ PAGE-006은 일반화 관계라 ID는 둘 다 유지 |
| ID 규칙 | `grep`으로 검사한 결과(2026-12-15): 기능 행 **73개**, 형식(`F-{DOMAIN}-{NNN}`, 도메인 목록 내) 위반 0, 중복 0, keep.md 55개 중 빠진 ID 0. 도메인별: NAV 9 · HOME 5 · BLOG 13 · BREAD 5 · LOC 6 · GALLERY 1 · PAGE 7 · SEARCH 9 · FORM 7 · SITEMAP 2 · API 7 · DATA 2. `tools/check_ids.py`는 아직 없어 위 일회성 검사로 대신했다 |
| 데이터 구축 가능성 | fixture로 정상값 전부 가능(작성자가 fixture 개수 확인 ✔). **fixture로 안 되는 것**: 비공개·제한 페이지(PAGE-006 · BLOG-008/011 · SEARCH-009 · API-006), 재료 연결 빵(BREAD-004), 임베드 블록(PAGE-002), 하위 메뉴(NAV-009), 10건 초과 검색(SEARCH-004), 빵 12·13개(BREAD-003) → Factory |
| 커버리지 | 경계가 있는 기능은 양쪽 포함: 빵 11/12/13, 검색 10/11, 영업 08:59/09:00/18:00/18:01, API limit 20/21 · offset 29/30. **빠진 곳**: 제한 페이지의 리다이렉트 대상(❓), 이미지 없는 홈(❓), 공백만 검색어(❓) — P2에서 확정 |
| 사람 확인 필요 | F-NAV-003(☰ 메뉴) · F-NAV-008(아이콘이 그려짐) · F-LOC-004(지도 그림) |
| 이 문서가 하지 않은 것 | 테스트 데이터·테스트 코드·소스 변경 없음. `keep.md` · `CLAUDE.md` 수정 없음 |

## 11. 사용자가 결정할 것

1. **새 ID 18개를 채택할지.** 일부는 기존 ID의 커버리지 행으로 합쳐도 된다(예: BLOG-013 → BLOG-004). 채택하면 `keep.md`에 한 번에 옮기고 `docs/glossary.md`에 도메인(`PAGE` · `DATA`)을 승인 기록한다.
2. **7절 정정 후보**를 P2의 실제 렌더 확인 뒤에 `keep.md`에 반영할지(추천), 지금 반영할지.
3. **`tests/features.yaml`의 형식.** 테스트 도구는 Django 기본 `manage.py test`로 확정됐고(Q6 해소) 헬퍼 파일은 `tests/helpers.py`로 바꿨다(`CLAUDE.md` 반영 완료). 남은 결정: `features.yaml`은 PyYAML 설치가 필요해 설치를 승인할지, JSON으로 바꿀지(`..\setup\lock-2022.txt`에 PyYAML 없음).
4. **API 오류 응답**을 상태 코드만 고정할지 `message` 문구까지 고정할지(9.0에서 v2 제거 예정).
5. **정답 데이터 출처**를 fixture 적재(추천)로 할지, Factory만으로 새로 만들지(검색 `bread` 6건 재현이 어려울 위험, 추정).

마음에 들지 않으면 「기능 N을 합쳐 줘」, 「○○ 기능을 더 쪼개 줘」, 「새 ID N을 빼 줘」처럼 다시 요청하면 된다.
