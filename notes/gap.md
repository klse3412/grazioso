# 격차(gap) — 이 저장소를 Wagtail 8.1 · Django 6 · Python 3.12로 올리기

작성일: 2026-12-15 · 상태: 초안(사용자 검토 전) · 이 문서를 만들면서 **저장소 코드는 고치지 않았다**(`git status`: 새 문서 3개만 추가됨).

## 0. 요약

1. **올리기를 막는 것 10개**를 찾았다. 코드 6개(제거된 모듈·API), 설치·이관 2개(판 고정, 한 번에 올릴 때의 이관 실패), 배포 설정 2개.
2. 막는 것 중 코드 6개를 **임시 복사본에서 최소로 고쳐 보니** `manage.py check`가 통과하고 주요 화면 12개가 모두 열렸다. 화면 HTML 차이는 거의 없었다. 즉 "고치는 양은 많아도, 화면이 크게 깨지지는 않는다".
3. **깨지는 기능은 3개**다: 검색 결과 1건 누락, 검색어 기록 3건 소실, 푸터 아이콘(FontAwesome) 대체 필요.

## 1. 확인 방법 (실측)

- 저장소 밖 임시 폴더에 `git archive HEAD`로 복사본을 만들고(DB·미디어는 복사), 새 가상환경 `.venv-t`(Python 3.12.10)에 **Wagtail 8.1.1 · Django 6.1.4 · Pillow 13.0.0 · Willow 1.12.0**을 설치했다. 임시 폴더는 `scratchpad\trial`이다.
- 막히는 곳을 하나씩 **복사본에서만** 고쳐 가며 `manage.py check` → `makemigrations --dry-run` → `migrate` → 화면·API 요청을 반복했다. 아래 「근거」는 원본 저장소의 파일:줄이다.
- **한계**: 로컬 SQLite와 개발 설정(`settings/dev.py`)만 확인했다. 운영 설정(`settings/production.py`)과 PostgreSQL·Elasticsearch는 실행하지 못했다. 브라우저에서 눈으로 본 확인(☰ 메뉴, 지도)은 하지 않았다.

## 2. 올리기를 막는 것

| # | 막는 것 | 실측 증상 | 근거 (파일:줄) | 해결 방향 |
|---|---|---|---|---|
| B1 | 의존성 판 고정이 옛 판에 묶여 있음 | `wagtail 8.1`을 `Django>=4.0,<4.1`과 함께 설치하면 **해결 불가**(wagtail 8.1은 django>=5.2 요구) | `requirements/base.txt:1`(Django<4.1) · `:3`(wagtail<2.17) · `:4`(wagtailfontawesome<1.2) · `:5`(debug-toolbar<4) | 목표 판으로 고정을 바꾼다(`debug-toolbar`는 9.0.0, `djangorestframework` 3.18.3 등이 함께 올라옴) |
| B2 | `wagtail.contrib.modeladmin` 제거됨 | 시작 시 `ModuleNotFoundError: No module named 'wagtail.contrib.modeladmin'` | `settings/base.py:57` · `base/wagtail_hooks.py:1-2` · `:71-72` | 관리 메뉴 그룹(Bread Categories · Bakery Misc)을 새 방식으로 다시 만들거나 제거. 해당 모델은 이미 스니펫으로 등록돼 있다(`base/models.py:26,85` · `breads/models.py:19,40,62`) |
| B3 | `wagtail.core` 모듈이 `wagtail`로 이동 | `ModuleNotFoundError: No module named 'wagtail.core'` (앱 등록부터 실패) | 코드 14줄: `settings/base.py:60` · `urls.py:9` · `base/blocks.py:3` · `base/models.py:16-17` · `base/templatetags/navigation_tags.py:3` · `base/management/commands/load_initial_data.py:8` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `search/views.py:5`. 마이그레이션 8개 파일 36줄(`base/0001`·`0002`, `blog/0001`·`0003`, `breads/0001`·`0003`, `locations/0001`·`0003`) | `wagtail.core.X` → `wagtail.X`(기계적 치환). 복사본에서 치환 후 통과함. 옛 마이그레이션 파일을 고쳐도 되는지는 결정 필요 |
| B4 | 편집 패널 API 제거 | `ModuleNotFoundError: No module named 'wagtail.admin.edit_handlers'` (`images.edit_handlers`, `snippets.edit_handlers`도 같음) | import: `base/models.py:8,19` · `blog/models.py:13,16,18` · `breads/models.py:7,14` · `locations/models.py:10,13`. 사용 24곳: `base/models.py:60,129,130,253,257,261,265,269,273,277,320,321,356,357` · `blog/models.py:38,82,83,156` · `breads/models.py:127,128,174` · `locations/models.py:123,169,170` | `StreamFieldPanel`·`ImageChooserPanel`·`PageChooserPanel`·`SnippetChooserPanel` → `FieldPanel`, import는 `wagtail.admin.panels`. 복사본에서 치환 후 통과함 |
| B5 | `wagtailfontawesome`가 8.1과 맞는 릴리스가 없음 | 1.1.4(현재 고정)와 **최신 1.2.1 둘 다** `wagtail.core.hooks`를 import해 `ModuleNotFoundError`. 또 `pkg_resources`가 필요해 Python 3.12 venv에 setuptools를 따로 설치해야 함 | `settings/base.py:65` · `templates/includes/head.html:30-31` · `requirements/base.txt:4` · `..\setup\lock-2022.txt:25`(`setuptools==81.0.0`) | 이 패키지를 쓰지 않는 쪽으로 바꾼다. 대체 방법은 **결정 필요**(R3 참고) |
| B6 | `Query` 모델이 이동 | `ImportError: cannot import name 'Query' from 'wagtail.search.models'` | `search/views.py:6`(`from wagtail.search.models import Query`) | `wagtail.contrib.search_promotions.models`에서 import. 그 앱은 이미 등록돼 있음(`settings/base.py:44`). 복사본에서 통과함 |
| B7 | 2.16 → 8.1을 **한 번에 이관하면 `migrate`가 실패** | 모든 마이그레이션은 OK로 적용되지만 마지막 `post_migrate`에서 `RuntimeError: 4 permission rename conflict(s) detected`(`add/change/delete/view_pagerevision` → `revision`)로 종료됨. 명령이 비정상 종료한다 | DB 이관(`bakerydemodb`), 코드 근거 없음(Wagtail·Django 내부 마이그레이션). 공식 문서: [Wagtail Upgrading](https://docs.wagtail.org/en/stable/releases/upgrading.html) | 단계별 이관(CLAUDE.md 5절) 또는 충돌한 권한을 수동 정리. 어느 쪽인지 결정 필요 |
| B8 | 새 마이그레이션이 필요함 | `makemigrations --dry-run`이 `base/0007`(formfield `choices`·`default_value`, formpage `from_address`·`to_address`)과 `blog/0004`(blogpagetag `tag`)를 만들려 함 | `base/models.py:330-367`(FormField·FormPage) · `blog/models.py:42`(BlogPageTag) · `.travis.yml:24`(`makemigrations --check`가 CI에서 실패) | 새 마이그레이션을 커밋한다. **정정(2026-12-15 추가 실측)**: `blog/0004`는 현재 판 `.venv`에서도 이미 밀려 있다(`makemigrations --check --dry-run` 종료 코드 1). 올려서 생기는 것은 `base/0007`뿐이다 |
| B9 | 운영 설정에 제거된 것이 있음 (**개발 설정에서는 실행 안 됨, 문서 근거만**) | Wagtail 8.1에는 검색 백엔드 `elasticsearch5`가 없다(설치본에는 `elasticsearch7·8·9`, `opensearch2·3`만 있음). `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`는 Django 5.1에서 제거됨([Deprecation timeline](https://docs.djangoproject.com/en/6.0/internals/deprecation/)) | `settings/production.py:54`(`elasticsearch5`) · `:51`(`RequestsHttpConnection`) · `:92`(`STATICFILES_STORAGE`) · `:101` `:110`(`DEFAULT_FILE_STORAGE`) · `requirements/production.txt:2`(`elasticsearch==5.5.3`) | 운영 환경을 쓸 때 새 설정(`STORAGES`, 검색 백엔드)으로 바꾼다. 이번 범위(로컬 SQLite)에서는 후순위 |
| B10 | Python·배포 고정이 옛 판 | 목표 Python 3.12와 다름 | `runtime.txt:1`(`python-3.10.2`) · `Dockerfile:1`(`python:3.9-slim`) · `:33`(`python3.9 -m venv`) | 3.12로 바꾼다. 이 컴퓨터에는 Docker가 없어 검증하지 못함 |

**참고(막지 않는 것)**: 현재 판 그대로 Python 3.12에 설치해도 `manage.py check`는 통과한다(단, setuptools 81이 있어야 함 — B5). 이 환경의 Pillow 9.5.0은 cp312 wheel로 설치됐다(`PIL 9.5.0`). 즉 "Pillow 9.5에 Python 3.12용 설치 파일이 없다"는 말은 **이 환경에서는 확인되지 않았다**(일반 PyPI 사정은 미확인).

## 3. 올리면 깨질 수 있는 기능

복사본에서 B1~B6을 최소로 고친 뒤 기존 판과 같은 요청을 보내 비교한 결과다.

| # | 기능 (keep.md) | 변화 (기존 → 목표 판) | 근거 (파일:줄) | 위험 | 해결 방향 |
|---|---|---|---|---|---|
| R1 | F-SEARCH-001 검색 | `bread` 검색: **6건 → 5건**. 빠진 것은 빵 「Bagel」. `update_index`를 다시 돌려도 같음. `sourdough`·`Iceland`·`baguette`·`zzzzqq`는 같다 | `search/views.py:26-36` · `breads/models.py:143-145`(`search_fields`) | **높음**(결과가 바뀜). 원인(새 검색 엔진 `modelsearch`의 일치 규칙)은 확인하지 못함 | 기대값이 현재 결과인지 새 결과인지 결정 필요. 원인 조사 필요 |
| R2 | F-SEARCH-006 · F-DATA-002 검색어 기록 | 원래 기록 3건(chocolate · london · circus, 2019년)이 이관 후 **사라짐**. 테이블 이름도 `wagtailsearch_query` → `wagtailsearchpromotions_query`로 바뀜 | `search/views.py:38-41`(`add_hit`) · 마이그레이션 `wagtailsearchpromotions.0004_copy_queries` | **중간**(데이터 소실). 화면에는 안 보임 | 소실이 허용되는지 결정. 이관 전 기록을 백업 |
| R3 | F-NAV-008 푸터 아이콘 | `wagtailfontawesome` 스타일시트 링크(`/static/wagtailfontawesome/css/fontawesome.css`)가 사라짐. 아이콘 클래스(`fa-github` 등)는 HTML에 그대로 남지만 **그릴 CSS가 없다**(화면으로 확인하지는 못함) | `templates/includes/footer.html:8-28` · `templates/includes/head.html:30-31` | **높음**(B5와 연결) | 글꼴 아이콘 CSS를 프로젝트에 직접 포함하거나 SVG로 교체(결정 필요) |
| R4 | F-PAGE-002 문단 블록 | 클래스가 `block-paragraph_block` → `w-block-paragraph_block block-paragraph_block`로 바뀜(기존 클래스는 남음) | `templates/blocks/paragraph_block.html:1` · `base/blocks.py:58-61` | 낮음 | HTML 스냅샷 비교 시 허용 차이로 기록 |
| R5 | F-FORM-001 문의 폼 | 이메일 입력에 `maxlength="320"` 속성이 붙음 | `base/models.py:330-367` | 낮음 | 허용 차이로 기록 |

**깨지지 않은 것(실측 동일)**: 화면 12개(홈·빵 목록·빵 상세·매장 목록·매장 상세·블로그·태그·갤러리·문의·소개·사이트맵) 응답 코드 일치. 블로그 글 순서, 태그 글, 매장 목록 순서, 메뉴 6개, 홈 CTA·푸터 문구, 검색 `sourdough`·`Iceland`·`baguette`·`zzzzqq`, 문의 전송과 감사 화면, 문의 DB 저장(1→2건), API 응답 항목 이름과 값(`/api/v2/pages/` 30건 · 항목 키 · `meta` 키 · 이미지 37건 · `fields=origin` 400), DB 페이지 31개·공개 31개·이미지 37개, 이미지 변환(285×200, Pillow 13). 이미지는 모두 JPEG이라 8.0의 WebP·AVIF 변경은 영향이 없다.

## 4. 이번 조사로 알게 된 keep.md 정정 필요 사항

| # | keep.md 항목 | 정정 내용 | 근거 |
|---|---|---|---|
| K1 | F-LOC-002 영업 상태 | 화요일·목요일은 **항상 「closed」**다. 코드가 `strftime('%a').upper()`(`TUE`·`THU`)로 비교하는데 DB 값은 `TUES`·`THUR`이라 절대 일치하지 않는다(기존 판·목표 판 모두 같음). 정답 데이터셋에 「화요일 10:00 → 영업 종료(현재 동작)」를 추가해야 한다 | `locations/models.py:185-197` · `locations/choices.py`(요일 값). 실측: 월·수·금 10:00은 True, 화·목 10:00은 False |
| K2 | F-NAV-007 404 | 개발 설정(`DEBUG=True`)에서 `/nope/`는 사이트의 404 화면이 아니라 **Django 기술 404 화면**이다. 사이트 404 화면(`404.html`)을 검증하려면 `DEBUG=False`여야 한다 | `settings/dev.py:3`(`DEBUG = True`) · `templates/404.html` |
| K3 | F-DATA-002 · F-SEARCH-006 검색어 기록 | 「8건」은 **틀린 숫자**다. 원래 3건이고, 나머지 5건은 내가 조사하느라 보낸 검색이 남긴 것이다(아래 5절) | DB 실측 |

## 5. 알려야 할 부작용 (내가 만든 것) — 해소됨

- 앞서 현재 사이트를 조사하면서 **검색 요청을 실제 로컬 DB(`bakerydemodb`)로 보냈다.** 검색은 검색어를 기록하므로 `wagtailsearch_query`에 5건(bread · zzzzqq · sourdough · iceland · baguette, 날짜 2026-12-15)이 추가됐고 `bread`는 조회수가 4가 됐다.
- **2026-12-15에 되돌렸다**(사용자 결정). 백업(`scratchpad\bakerydemodb.before-revert`)을 만든 뒤 2026-12-15 날짜의 조회 기록 5건과 그 검색어 5건만 지웠다. 결과: 검색어 3건(chocolate · london · circus, 2019년 기록 그대로), 페이지 31 · 이미지 37 · 문의 제출 1은 변화 없음.
- 같은 일을 막기 위해 `CLAUDE.md` 9절 금지 목록에 「원본 DB에 쓰기 금지」를 추가했다.

## 6. 결정 기록 (2026-12-15, 모두 추천대로)

| # | 사항 | 결정 | 반영한 곳 |
|---|---|---|---|
| 1 | B7 한 번에 이관하면 `migrate` 실패 | **단계별로 올린다.** 시험 이관에서 확인된 권한 이름 충돌이 근거 | `CLAUDE.md` 5절(P4 진행 방식) |
| 2 | R1 검색 `bread` 5건 · R2 검색어 3건 소실 | **기대값은 기존 값을 고정한다**(6건, 3건). 새 판의 결과를 받아들이지 않고 원인을 조사해 맞춘다 | `notes/keep.md` F-SEARCH-001 · F-DATA-002 |
| 3 | R3/B5 푸터 아이콘 | **아이콘 CSS를 프로젝트에 직접 포함하고, 판 올리기와 분리한다.** `wagtailfontawesome`는 쓰지 않는다 | `notes/keep.md` F-NAV-008 · `CLAUDE.md` Q3 |
| 4 | B3 옛 마이그레이션의 `wagtail.core` import | **`wagtail.core.X` → `wagtail.X` import 경로만 치환을 허용한다**(다른 변경 금지). 이 항목은 내가 추천안을 제시하지 못한 채 진행해서 **기본값으로 정한 것**이니 이의가 있으면 알려 주세요 | `CLAUDE.md` 12절 결정 기록 |
| 5 | 오염된 검색어 5건 | **되돌렸다**(5절) | 위 5절 |
| 6 | `keep.md` 정정 3건 | **반영했다**: F-LOC-002 화·목 항상 closed(현재 동작 고정), F-NAV-007 `DEBUG=False`에서만 사이트 404, F-DATA-002 검색어 3건 | `notes/keep.md` |

## 7. 아직 정해지지 않은 것

- R1의 원인(새 검색 엔진에서 「Bagel」이 `bread` 검색에서 빠지는 이유)은 조사하지 않았다. 올리는 단계에서 조사한다.
- R2에서 3건을 지키는 방법(이관 전 백업·이관 후 복원 등)은 올리는 단계에서 정한다.
- B1~B10 중 B9(운영 설정)와 B10(Python·Docker 고정)은 이번 범위(로컬 SQLite) 밖이라 후순위다. 언제 할지는 정하지 않았다.
