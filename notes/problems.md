# 문제 기록 — 올리기를 막는 것과 기능을 깨뜨릴 수 있는 것

작성일: 2026-12-15 · 상태: **확정**(2026-12-15 사용자가 추천안 승인: 5절 결정 기록). 무엇을 올릴지 고르는 일은 사용자 몫으로 남아 있다 · 근거: `notes/gap.md`(차이 분석), `notes/request.md`(요청 8가지), `notes/keep.md`(체크리스트). 코드는 고치지 않았다.

## 0. 요약

1. `gap.md`의 줄 중 **문제로 올린 것은 11개**(ISS-01~11)다. 올리기를 막는 것 8개(`gap.md`의 B1~B8)와, 기능을 깨뜨릴 수 있는 것 3개(R1~R3)다. 번호는 다시 매겼다(B5→ISS-06, B6→ISS-05, R1→ISS-10, R2→ISS-11, R3→ISS-07).
2. **뺀 줄은 10개**로 「올리지 않은 줄」(4절)에 이유를 한 줄씩 적었다. 그중 B9(운영 설정)·B10(Python·Docker 고정)은 막는 것이 맞지만 이번 검증 범위(로컬 SQLite) 밖이라 뺐다. 이 둘은 범위 밖으로 확정했다(5절).
3. 문제 11개는 **세 묶음**으로 얽혀 있어 낱개로 풀 수 없다(1절): ① 앱이 뜨지 않는 묶음 ② 이관·마이그레이션 묶음 ③ 푸터 아이콘 묶음.

## 1. 얽힌 문제 묶음 (함께 풀어야 하는 것)

| 묶음 | 문제 | 왜 함께인가 |
|---|---|---|
| **A. 앱이 뜨지 않는 묶음** | ISS-01 · 02 · 03 · 04 · 05 | `manage.py check`는 오류를 하나 고치면 다음 오류가 나오는 식으로 **차례로** 드러난다(시험 이관에서 확인). 한 곳만 고치면 통과하지 않는다. 다섯 개를 모두 고쳐야 `check`가 통과한다. ISS-01은 이 모두의 전제다 |
| **B. 이관·마이그레이션 묶음** | ISS-03(마이그레이션 부분) · 08 · 09 · 11 | 옛 마이그레이션의 `wagtail.core` import를 고쳐야(ISS-03) 이관이 돌고, 한 번에 이관하면 실패하며(ISS-08), 새 마이그레이션이 필요하고(ISS-09), 검색어 기록 소실(ISS-11)은 이관 중 데이터 복사에서 생긴다. **단계별 이관 경로를 정하는 일 하나로 풀린다** |
| **C. 푸터 아이콘 묶음** | ISS-01(`requirements/base.txt:4`) · 06 · 07 | 같은 패키지(`wagtailfontawesome`)가 ISS-01의 고정, ISS-06의 시작 실패, ISS-07의 화면 영향으로 나뉘어 나타난다. 패키지를 빼면 ISS-06은 풀리지만 ISS-07(아이콘 CSS)이 따라서 생긴다. **ISS-06과 07은 같이 풀어야** 한다 |
| 검색 | ISS-05 · 10 · 11 | 검색 이관 문제는 세 줄이지만 원인이 다르다. ISS-05는 import 위치(쉬움), ISS-10은 결과가 달라지는 것(원인 불명), ISS-11은 기록 소실(이관 방식). **같은 화면에서 확인하므로 함께 시험**한다 |

## 2. 문제 목록

표기: 종류 = 「막는 것」(올릴 수 없다) / 「깨뜨림」(올려도 기능이 달라진다). 영향 기능은 `keep.md` ID. 확인 수준은 시험 이관(저장소 밖 복사본, 2026-12-15)에서 **실행으로 본 것**과 **문서만**으로 구분한다.

### ISS-01 판 고정이 옛 판에 묶여 있다 — 막는 것 · 묶음 A·C

| 항목 | 내용 |
|---|---|
| 근거 | `requirements/base.txt:1`(`Django>=4.0,<4.1`) · `:3`(`wagtail>=2.16,<2.17`) · `:4`(`wagtailfontawesome>=1.1.3,<1.2`) · `:5`(`django-debug-toolbar>=3.2,<4`). 실행: Wagtail 8.1을 이 고정과 함께 설치하면 해결 불가(8.1은 Django 5.2 이상 요구) |
| 영향 기능 | 전부(설치가 안 되면 아무것도 못 돌린다) |
| 완료 상태 | 새 가상환경 `.venv-target`(Python 3.12)에 **Wagtail 8.1.x · Django 6.1.x**가 설치되고, 고정 파일이 그 판을 가리킨다 |
| 직접 확인 | `uv pip list --python .\.venv-target\Scripts\python.exe` 출력에서 `wagtail`·`django` 판 번호를 본다. `py -3.12 --version`은 3.12.x여야 한다(기본 `python`은 3.15라 쓰지 않는다) |
| 메모 | 고정을 바꾸면 `django-debug-toolbar`·`djangorestframework` 판도 같이 올라온다(시험에서는 9.0.0 · 3.18.3). `:4`는 ISS-06과 함께 처리한다 |

### ISS-02 `wagtail.contrib.modeladmin`이 없어졌다 — 막는 것 · 묶음 A

| 항목 | 내용 |
|---|---|
| 근거 | `settings/base.py:57` · `base/wagtail_hooks.py:1-2` · `:71-72`. 실행: `ModuleNotFoundError: No module named 'wagtail.contrib.modeladmin'`. 현재 `modeladmin` 문자열 5줄 |
| 영향 기능 | 앱 시작 전체. 관리 화면 메뉴(범위 밖)가 달라진다 |
| 완료 상태 | `settings/base.py`와 `wagtail_hooks.py`에 `modeladmin`이 남지 않고, 서버가 오류 없이 뜬다. 해당 모델은 스니펫으로 이미 등록돼 있다(`base/models.py:26,85` · `breads/models.py:19,40,62`) |
| 직접 확인 | `git grep -n modeladmin -- bakerydemo`가 0줄. `.\.venv-target\Scripts\python.exe manage.py check`에 `ModuleNotFoundError`가 없다 |
| 결정됨 | 관리 메뉴 그룹(Bread Categories · Bakery Misc)은 **다시 만들지 않고 뺀다**(2026-12-15, `/admin/`은 범위 밖). 모델은 스니펫으로 이미 등록돼 있어 관리 화면에서 계속 편집할 수 있다 |

### ISS-03 `wagtail.core`가 `wagtail`로 옮겨졌다 — 막는 것 · 묶음 A·B

| 항목 | 내용 |
|---|---|
| 근거 | 코드 14줄: `settings/base.py:60` · `urls.py:9` · `base/blocks.py:3` · `base/models.py:16-17` · `base/templatetags/navigation_tags.py:3` · `base/management/commands/load_initial_data.py:8` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `search/views.py:5`. 마이그레이션 36줄(8파일). 실행: `No module named 'wagtail.core'` |
| 영향 기능 | 앱 시작 전체, 데이터 이관 |
| 완료 상태 | 코드 14줄과 마이그레이션 36줄 모두 `wagtail.X`로 바뀌고 `wagtail.core`가 남지 않는다. **마이그레이션은 import 경로만 바꾼다**(2026-12-15 기본값 결정, 이의 시 변경) |
| 직접 확인 | `git grep -n "wagtail\.core" -- bakerydemo`가 0줄(지금은 코드 14 + 마이그레이션 36 = 50줄). `git diff`에서 마이그레이션 변경이 import 줄뿐인지 눈으로 본다 |

### ISS-04 편집 패널 API가 없어졌다 — 막는 것 · 묶음 A

| 항목 | 내용 |
|---|---|
| 근거 | `wagtail.admin.edit_handlers` · `wagtail.images.edit_handlers` · `wagtail.snippets.edit_handlers`가 없다. 사용: `base/models.py:8,19,60,129,130,253,257,261,265,269,273,277,320,321,356,357` · `blog/models.py:13,16,18,38,82,83,156` · `breads/models.py:7,14,127,128,174` · `locations/models.py:10,13,123,169,170`. 현재 해당 패턴 36줄 |
| 영향 기능 | 앱 시작 전체(모델 정의 단계에서 실패) |
| 완료 상태 | `StreamFieldPanel`·`ImageChooserPanel`·`PageChooserPanel`·`SnippetChooserPanel`·`edit_handlers`가 남지 않고 `FieldPanel`·`wagtail.admin.panels`로 바뀐다. **모델의 필드 자체는 바뀌지 않아야 한다**(새 마이그레이션은 ISS-09 범위 안에서만) |
| 직접 확인 | `git grep -nE "edit_handlers\|StreamFieldPanel\|ImageChooserPanel\|PageChooserPanel\|SnippetChooserPanel" -- bakerydemo`가 0줄 |

### ISS-05 `Query` 모델이 옮겨졌다 — 막는 것 · 묶음 A · 검색

| 항목 | 내용 |
|---|---|
| 근거 | `search/views.py:6`(`from wagtail.search.models import Query`) · `:38-41`(`Query.get(...).add_hit()`). 실행: `ImportError: cannot import name 'Query'` |
| 영향 기능 | F-SEARCH-001(검색) · F-SEARCH-006(검색어 기록) |
| 완료 상태 | `Query`를 `wagtail.contrib.search_promotions.models`에서 가져오고(앱은 이미 등록됨, `settings/base.py:44`), 검색이 200으로 응답하며 검색어가 기록된다 |
| 직접 확인 | 서버 시작 시 `ImportError` 없음. 검색 화면은 **복사본 DB에서만** 시험한다(원본 DB에서 검색하면 검색어가 기록된다) |

### ISS-06 `wagtailfontawesome`가 8.1과 맞는 판이 없다 — 막는 것 · 묶음 C

| 항목 | 내용 |
|---|---|
| 근거 | `settings/base.py:65` · `templates/includes/head.html:30-31`(`{% load wagtailfontawesome %}` · `{% fontawesome_css %}`) · `requirements/base.txt:4`. 실행: 1.1.4와 최신 1.2.1 **둘 다** `wagtail.core.hooks`를 import해 `ModuleNotFoundError`. `pkg_resources`도 필요해 Python 3.12에서 setuptools를 따로 깔아야 한다(`..\setup\lock-2022.txt:25`) |
| 영향 기능 | 앱 시작 전체, F-NAV-008 |
| 완료 상태 | `wagtailfontawesome`가 설정·템플릿·고정 파일에서 모두 없어지고, 서버가 뜨며 푸터 아이콘이 그려진다(ISS-07과 같은 상태) |
| 직접 확인 | `git grep -n -i wagtailfontawesome -- bakerydemo requirements`가 0줄(지금은 4줄: `settings/base.py:65` · `head.html:30` · `:31` · `requirements/base.txt:4`). 새 판 환경에 setuptools를 추가로 깔지 않아도 서버가 뜬다 |
| 결정됨 | `wagtailfontawesome`는 쓰지 않는다(2026-12-15) |

### ISS-07 푸터 아이콘 CSS가 사라진다 — 깨뜨림 · 묶음 C

| 항목 | 내용 |
|---|---|
| 근거 | `templates/includes/footer.html:8-28`(`fa-github` · `fa-twitter` · `fa-link` 클래스). 시험 이관 HTML에서 `/static/wagtailfontawesome/css/fontawesome.css` 링크가 사라졌고(`head.html:30-31`), 클래스는 그대로 남아 **그릴 CSS가 없다**. 화면으로 직접 보지는 못함(**미확인**) |
| 영향 기능 | ★ F-NAV-008(푸터 아이콘 3개) |
| 완료 상태 | 푸터에 GitHub · Twitter · wagtail.org 아이콘 3개가 그려지고 글꼴 파일 요청이 200이다. 아이콘 CSS는 **프로젝트에 직접 포함**한다(판 올리기와 분리, 2026-12-15 결정) |
| 직접 확인 | 브라우저로 홈 맨 아래를 본다. 개발자 도구 Network에서 글꼴·CSS 요청이 모두 200인지 본다. **눈으로 보는 확인이라 자동 테스트로는 어렵다** |

### ISS-08 한 번에 이관하면 `migrate`가 실패한다 — 막는 것 · 묶음 B

| 항목 | 내용 |
|---|---|
| 근거 | 실행: 2.16.3 → 8.1을 한 번에 `migrate`하면 마이그레이션은 모두 적용되지만 마지막 `post_migrate`에서 `RuntimeError: 4 permission rename conflict(s) detected`(`add/change/delete/view_pagerevision` → `*_revision`)로 비정상 종료. 코드 근거는 없다(Wagtail 내부). 공식 권고도 릴리스를 하나씩 올리는 것 |
| 영향 기능 | F-DATA-001 · F-DATA-002(DB가 이관되다 말면 데이터 일치를 보장할 수 없다) |
| 완료 상태 | **단계별 경로**(중간에 거칠 Wagtail·Django 판)가 정해지고, 각 단계에서 `migrate`가 오류 없이 끝난다. 최종 단계에서 `manage.py migrate`의 종료 코드가 0이다 |
| 직접 확인 | 단계마다 복사본 DB에서 `manage.py migrate` 뒤 `echo $LASTEXITCODE`(PowerShell)가 0. 단계 경로는 P0에서 릴리스 노트로 정해 사용자 확인을 받는다 |
| 메모 | 경로를 정하는 일은 3.x–7.x 릴리스 노트를 아직 읽지 않았다(`CLAUDE.md` 13절 「아직 읽지 않은 것」) |

### ISS-09 새 마이그레이션이 필요하다 — 막는 것 · 묶음 B

| 항목 | 내용 |
|---|---|
| 근거 | 실행: `makemigrations --dry-run`이 `base/0007`(`FormField`의 `choices`·`default_value`, `FormPage`의 `from_address`·`to_address`)과 `blog/0004`(`BlogPageTag.tag`)를 만들려 한다. `base/models.py:330-367` · `blog/models.py:42`. `.travis.yml:24`의 `makemigrations --check`가 CI에서 실패한다. **추가 실측(2026-12-15, 현재 판 `.venv`)**: `makemigrations --check --dry-run`이 **올리기 전에도 이미** `blog/0004_alter_blogpagetag_tag` 한 건을 요구하며 종료 코드 1이다(`base/0007`은 목표 판에서만 나옴). 즉 `blog/0004`는 올려서 생기는 변화가 아니라 **원래 있던 어긋남**이다(원인은 확인하지 못함, 추측: 설치된 `django-taggit` 판이 원본 마이그레이션 이후 바뀜) |
| 영향 기능 | F-FORM-001~004(문의 폼) · F-BLOG-003~004(태그) |
| 완료 상태 | 새 마이그레이션 파일이 커밋되고, 목표 판에서 `manage.py makemigrations --check`가 변경 없음(종료 코드 0)을 낸다. 문의 폼 항목 5개·제출 1건이 이관 뒤에도 그대로다. **현재 판에서는 이 점검이 이미 1(blog/0004)이라 기준점의 통과 조건으로 쓰지 않는다** |
| 직접 확인 | `.\.venv-target\Scripts\python.exe manage.py makemigrations --check --dry-run`이 "No changes detected". 복사본 DB에서 `wagtailforms_formsubmission` 행 수가 1 |

### ISS-10 검색 `bread`가 6건에서 5건으로 줄었다 — 깨뜨림 · 검색

| 항목 | 내용 |
|---|---|
| 근거 | 실행: 같은 요청에서 기존 판 6건, 새 판 5건. 빠진 것은 빵 「Bagel」. `update_index`를 다시 돌려도 같다. `sourdough`(1) · `Iceland`(7) · `baguette`(1) · `zzzzqq`(0)은 같다. `search/views.py:26-36` · `breads/models.py:143-145`(`search_fields`) |
| 영향 기능 | ★ F-SEARCH-001(검색). 요청 8가지 중 「검색」 |
| 완료 상태 | `bread` 검색이 **6건**(Bagel · Black bread · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread)이다. **기대값은 6건으로 고정**(2026-12-15 결정). 새 판 결과 5건을 받아들이지 않는다 |
| 직접 확인 | 복사본 DB에서 `/search/?q=bread`(검색 파라미터는 `q`다, `search/views.py:15`)를 열어 건수와 빵 이름을 센다 |
| 원인 | **원인 불명.** 새 검색 엔진(`modelsearch`)의 일치 규칙이 바뀌었을 가능성이 있다(추정). 한 확장성 조사(서브에이전트, **추정**)는 「Bagel」의 색인 본문에는 `bread`가 없는데 기존 판은 6건으로 보이며, 이미지 39번과 페이지 39번의 pk가 같아 색인이 서로 얽혔을 가능성을 제기했다. 미검증 |

### ISS-11 검색어 기록 3건이 이관 중 사라진다 — 깨뜨림 · 묶음 B · 검색

| 항목 | 내용 |
|---|---|
| 근거 | 실행: 이관 뒤 원래 3건(chocolate · london · circus, 2019년 조회 기록)이 새 테이블 `wagtailsearchpromotions_query`로 옮겨지지 않고 사라졌다. 테이블 이름도 `wagtailsearch_query` → `wagtailsearchpromotions_query`로 바뀐다. 마이그레이션 `wagtailsearchpromotions.0004_copy_queries`가 원인으로 보이나 **확인하지 못했다**. `search/views.py:38-41` |
| 영향 기능 | F-SEARCH-006(검색어 기록) · ★ F-DATA-002(다른 DB 데이터가 그대로) |
| 완료 상태 | 이관 뒤에도 검색어 3건과 일별 조회 3행(2019-02-11 · 02-15 · 02-24)이 그대로다. **기대값 3건 고정**(2026-12-15 결정). 지키는 방법(이관 전 백업·이관 후 복원 등)은 올리는 단계에서 정한다 |
| 직접 확인 | 복사본 DB로 이관 후 sqlite로 새 테이블(`wagtailsearchpromotions_query`) 행 수가 3인지 센다. 읽기 전용(`mode=ro`)으로 연다 |

## 3. 문제 요약 표

| ID | 문제 | 종류 | 묶음 | 영향 기능 | 확인 수준 |
|---|---|---|---|---|---|
| ISS-01 | 판 고정이 옛 판에 묶임 | 막는 것 | A·C | 전부 | 실행 |
| ISS-02 | `modeladmin` 제거 | 막는 것 | A | 앱 시작 | 실행 |
| ISS-03 | `wagtail.core` 이동 | 막는 것 | A·B | 앱 시작·이관 | 실행 |
| ISS-04 | 편집 패널 API 제거 | 막는 것 | A | 앱 시작 | 실행 |
| ISS-05 | `Query` 이동 | 막는 것 | A·검색 | F-SEARCH-001·006 | 실행 |
| ISS-06 | `wagtailfontawesome` 불가 | 막는 것 | C | 앱 시작·F-NAV-008 | 실행 |
| ISS-07 | 푸터 아이콘 CSS 소실 | 깨뜨림 | C | F-NAV-008 | **미확인(화면)** |
| ISS-08 | 한 번에 이관 시 `migrate` 실패 | 막는 것 | B | F-DATA-001·002 | 실행 |
| ISS-09 | 새 마이그레이션 필요 | 막는 것 | B | F-FORM·F-BLOG | 실행 |
| ISS-10 | 검색 `bread` 6→5건 | 깨뜨림 | 검색 | F-SEARCH-001 | 실행(원인 불명) |
| ISS-11 | 검색어 기록 3건 소실 | 깨뜨림 | B·검색 | F-SEARCH-006·F-DATA-002 | 실행(원인 미확인) |

## 4. 올리지 않은 줄 (이유 한 줄씩)

| `gap.md` 줄 | 이유 |
|---|---|
| B9 운영 설정(`settings/production.py:54,92,101,110` · `requirements/production.txt:2`) | 막는 것이 맞지만 **운영 설정(PostgreSQL·Elasticsearch·S3)은 이번 검증 범위(로컬 SQLite) 밖**이고 실행해 보지 못했다. **범위 밖으로 확정**(5절), 별도 과제로 남긴다 |
| B10 Python·Docker 고정(`runtime.txt:1` · `Dockerfile:1,33`) | 막는 것이 맞지만 이 컴퓨터에는 Docker가 없어 검증할 수 없고 로컬 검증 범위 밖이다. **범위 밖으로 확정**(5절), 별도 과제로 남긴다 |
| R4 문단 블록 클래스 추가(`block-paragraph_block` → `w-block-paragraph_block block-paragraph_block`) | 기존 클래스가 **그대로 남아** 기능이 깨지지 않는다. HTML 비교 때 허용 차이로만 기록 |
| R5 이메일 입력에 `maxlength="320"` 추가 | 기능이 깨지지 않는 **추가 속성**이다. 허용 차이로만 기록 |
| K1 F-LOC-002 화·목 항상 closed | **이미 있던 버그**이고 올려서 생긴 변화가 아니다. 현재 동작 그대로 고정하기로 결정했고 `keep.md`에 반영됨 |
| K2 개발 설정의 404는 Django 기술 화면 | 올려서 깨지는 것이 아니라 **검증 조건**(`DEBUG=False`) 문제다. `keep.md`에 반영됨 |
| K3 검색어 「8건」 정정 | 문서 오류의 정정이다. 반영됨 |
| `gap.md` 5절 부작용(내가 남긴 검색어 5건) | 이미 되돌렸다(해소됨) |
| `gap.md` 2절 「참고」(Pillow 9.5 cp312 wheel, 막지 않는 것) | 막지 않는 것이다. 문제가 아니라 사실 기록 |
| `gap.md` 3절 「깨지지 않은 것」 | 실측으로 **같음이 확인된** 기능이라 문제가 아니다(화면 12개 · API · 문의 저장 · 이미지 변환 등) |

## 5. 결정 기록과 남은 선택

**결정됨 (2026-12-15, 추천대로)**

| # | 사항 | 결정 | 반영 |
|---|---|---|---|
| 1 | B9(운영 설정) · B10(Python·Docker 고정) | **이번 범위에 넣지 않는다.** 로컬 SQLite 검증 범위 밖이고 Docker가 없어 완료를 판정할 수 없다. 4절에 남기고 별도 과제로 기록한다 | 4절 |
| 2 | ISS-02 관리 메뉴 그룹 | **다시 만들지 않고 뺀다** | ISS-02 |
| 3 | ISS-03 마이그레이션 import | 이의가 없어 **기본값 유지**(`wagtail.core.X` → `wagtail.X` 경로 치환만 허용) | ISS-03 |

**남은 선택 (사용자 몫)**

- 문제 11개 중 이번에 올릴 것을 고른다. 규칙은 하나다: **묶음 A(ISS-01~05)는 하나만 고를 수 없고 함께 올려야 한다**(1절). ISS-06과 07, ISS-03·08·09·11도 같은 묶음 단위로 고른다.

마음에 들지 않으면 「문제 N을 빼 줘」, 「문제 N을 합쳐 줘」, 「4절 ○○ 줄을 문제로 올려 줘」처럼 다시 요청하면 된다.
