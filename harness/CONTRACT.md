# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

작성일: 2026-12-15 · 상태: **초안**(사용자 검토 전, 확정 뒤 고치지 않는다)

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능(회귀)과, 「됐다」고 말해도 되는 조건(완료 기준), 고칠 파일과 고치지 않을 파일(변경 범위)의 목록이다.
- 요청: `notes/request.md` · 규칙: `CLAUDE.md` · 문제 기록: `notes/problems.md`(ISS-01~11) · 기능 체크리스트: `notes/keep.md`(55개) · `docs/spec/FEATURE_CHECKLIST.md`(73개)
- 테스트가 「맞다」고 볼 값은 업무 규칙으로 계산한 값이 **아니다**. **2022년 원본(현재 판 `.venv`)이 실제로 낸 출력**이다(`CLAUDE.md` 「테스트 표준」 6번). 사람이 보고 이상한 값(명백한 버그)은 그대로 굳히지 말고 묻는다. 현재 합의된 예: 화·목 영업 상태는 항상 「closed」(코드 버그, 현재 동작 그대로 고정).
- 기대값 파일은 `tests/expected/`에 둔다. 올리는 중에는 고치지 않는다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 1 목표 · 2 유지할 기능 · 3 완료 기준 · 4 변경 범위 | 올리기 전(P0~P1) | Claude가 쓰고 내가 읽고 확정 |
| 2절의 「지키는 테스트」 칸 · 3절의 `N0`(기준점 테스트 수) | P2 테스트 작성이 끝날 때 | Claude(테스트 스킬) |
| 4절의 「분석 후 정함」 칸 | P4 원인 분석(`analyze-cause`)이 끝날 때 | Claude가 채우고 내가 판단 |

## 1. 목표

| 항목 | 값 |
|---|---|
| 현재 판 | Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3 · Pillow 9.5.0 (`.venv`, `..\setup\lock-2022.txt`와 일치) |
| 목표 판 | **Wagtail 8.1 · Django 6(6.1) · Python 3.12** (`.venv-target`) |
| 지킬 것 | `notes/request.md`의 8가지(아래 2절). 유저 화면(`/`)과 `/api/v2/`만. `/admin/`은 범위 밖 |
| 올리는 방식 | **릴리스를 하나씩**(단계별). 한 번에 올리면 `migrate`가 권한 이름 충돌 4건으로 실패했다(ISS-08). 단계마다 같은 테스트를 통과해야 다음으로 간다 |
| 범위 밖(별도 과제) | 운영 설정(B9: `settings/production.py` · `requirements/production.txt`), Python·Docker 고정(B10: `runtime.txt` · `Dockerfile`), 프런트 자산(jQuery · bootstrap.js · FontAwesome) 교체, 화·목 영업 버그 수정, API v2 이후(9.0) |

## 2. 유지할 기능

요청서의 8가지를 체크리스트 기능에 잇는다. 기대값은 `notes/keep.md`의 정답 데이터셋(현재 사이트 실측값)이다. ★는 올릴 때 특히 깨지기 쉬운 기능이다.

| 요청 | 지킬 기능 (ID) | 기대값 (현재 사이트가 실제로 낸 값) | 지키는 테스트 |
|---|---|---|---|
| ① 메뉴 | 위 메뉴(F-NAV-001) · 활성 표시(F-NAV-002) · ★☰ 모바일 메뉴(F-NAV-003) · 로고(F-NAV-004) · 빵 부스러기(F-NAV-005) | `/` 메뉴 6개 Breads · Locations · Blog · Gallery · Contact Us · About, 링크 6개 모두 200. ☰는 사람이 브라우저로 확인 | P2에서 채움 |
| ② 블로그 | 목록 순서(F-BLOG-001) · 태그 필터(F-BLOG-004) | `/blog/` 6개: The Great Icelandic Baking Show · Desserts with Benefits · Bread and Circuses · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread · Tracking Wild Yeast. `/blog/tags/yeast/` 3개 · `/blog/tags/dessert/` 1개 | P2에서 채움 |
| ③ 빵 | 원산지·종류(F-BREAD-002) · 빵 상세(F-BREAD-004) | Bolani: Afghanistan · Flatbread / Bhakri: India / Pakistan · Unleavened Flatbread / Baguette: France · Yeast bread | P2에서 채움 |
| ④ 매장 | ★영업 상태(F-LOC-002) · 영업시간(F-LOC-003) | Reykjavik 월 09:00·18:00 영업, 08:59·18:01 종료, 일요일 종료. **화·목은 시간 안이어도 항상 closed**(현재 동작 고정) | P2에서 채움 |
| ⑤ 검색 | ★검색 결과(F-SEARCH-001) · 결과 없음(002) · 빈 검색어(003) · 검색어 기록(006) | `q=bread` **6건**(Bagel 포함) · `sourdough` 1 · `Iceland` 7 · `baguette` 1 · `zzzzqq` 0. 파라미터는 `q`다(`?query=`는 무시됨) | P2에서 채움 |
| ⑥ 문의 | ★감사 화면(F-FORM-002) · ★DB 저장(F-FORM-004) | 필수 5개 모두 채워 전송 → 「Thanks! We've received your message and will get back to you shortly.」, 제출 +1. 비우면 감사 화면 아님·저장 안 됨 | P2에서 채움 |
| ⑦ 외부 연동 API | ★페이지 응답(F-API-001) · 상세(002) · 필터(003) · 이미지·문서(004) | `/api/v2/pages/` `total_count` 30, 항목 키 `id`·`meta`·`title`만, 첫 항목 id 60 · `base.HomePage` · slug `home`. `?fields=origin` → 400. 이미지 37 · 문서 0 | P2에서 채움 |
| ⑧ 데이터 | ★페이지·이미지(F-DATA-001) · ★그 밖의 DB 데이터(F-DATA-002) | 페이지 31(공개 31) · 이미지 37 · 문서 0 · 「Bakeries」 11 · People 4 · 태그 13 · **검색어 3**(chocolate · london · circus) · 문의 제출 1 | P2에서 채움 |
| (요청서 밖 ★) | 푸터 아이콘(F-NAV-008) · 이미지 변환(F-PAGE-004) · 정적 파일(F-PAGE-005) | 아이콘 3개가 그려짐 · 변환 폭×높이(1920×600 등) · CSS 7·JS 2 모두 200 | P2에서 채움 |

알려진 위험(`notes/problems.md`): 검색 `bread`가 새 판에서 5건으로 줄어듦(ISS-10) · 검색어 3건이 이관 중 사라짐(ISS-11) · 푸터 아이콘 CSS(ISS-07). 기대값을 바꾸지 않고 코드·설정으로 맞춘다.

## 3. 완료 기준 — 「됐다」를 무엇으로 확인하나

4개가 모두 참이어야 끝이다(`CLAUDE.md` 5절). 하나라도 거짓이면 미완료다. 「돌아간다」만으로는 끝이 아니다.

| # | 조건 | 확인 방법 (명령 또는 증거) | 통과 값 |
|---|---|---|---|
| 1 | 목표 판으로 동작 | `uv pip list --python .\.venv-target\Scripts\python.exe` · `.\.venv-target\Scripts\python.exe manage.py check` | Python 3.12.x · wagtail 8.1.x · django 6.1.x. `check`에 오류 없음 |
| 2 | 유저 기능이 그대로 | `.\.venv-target\Scripts\python.exe manage.py test` 전체 실행 | 요약 줄 `Ran N tests … OK`에서 **N ≥ N0**(P2 종료 때 기록한 수, 지금은 미정), 건너뜀·예상 실패 0. **테스트 0개도 `OK`·종료 코드 0이다**(`Ran 0 tests … OK` 실측) — N을 반드시 본다. 사람 확인: ☰ 메뉴(F-NAV-003) · 푸터 아이콘(F-NAV-008) · 지도(F-LOC-004) |
| 3 | API 응답·DB 데이터가 그대로 | 위 테스트의 API 기대값 일치 + 복사본 DB를 이관한 뒤 개수 조회(읽기 전용) | 페이지 31 · 공개 31 · 이미지 37 · 검색어 3 · 문의 제출 1 · People 4 · 태그 13. **원본 `bakerydemodb`의 해시가 기준점 때와 같다**(원본에 쓰지 않았다는 증거) |
| 4 | 기준점·결과가 커밋됨 | `git log` · `git tag` · `git status` · `git diff baseline-2022 -- tests/expected` | 태그 `baseline-2022`와 단계별 `step-N` 존재(사용자가 한다), `git status` 깨끗, `tests/expected/` 차이 없음 |

- 단계마다(`step-N`) 2번이 같은 테스트로 통과해야 다음 단계로 간다.
- 실패하면 어느 단계의 어느 변경인지 특정해 보고하고 **테스트와 기대값은 두고 멈춘다**.
- `N0`(기준점 테스트 수) · DB 해시 · 파일 목록 해시는 P2·P3에서 `docs/`에 기록한다. 비밀값·개인정보는 적지 않는다.

## 4. 변경 범위

### 고칠 파일 (확정 전 단계에서는 읽기만. 고칠 때마다 `CLAUDE.md` 「폴더별 권한」대로 묻는다)

| 파일 (근거 줄) | 무엇을 | 문제 | 묶음 | 권한 |
|---|---|---|---|---|
| `requirements/base.txt:1,3,4,5` | 판 고정을 목표 판으로, `wagtailfontawesome` 제거 | ISS-01 · 06 | A · C | **묻고 고친다** |
| `bakerydemo/settings/base.py:57,60,65` | `modeladmin` · `wagtail.core` · `wagtailfontawesome` 항목 | ISS-02 · 03 · 06 | A · C | 묻는다 |
| `bakerydemo/base/wagtail_hooks.py:1-2,71-72` | `modeladmin` 메뉴 그룹 제거(다시 만들지 않음) | ISS-02 | A | 묻는다 |
| `bakerydemo/urls.py:9` · `base/blocks.py:3` · `base/models.py:16-17` · `base/templatetags/navigation_tags.py:3` · `base/management/commands/load_initial_data.py:8` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `search/views.py:5` | `wagtail.core.X` → `wagtail.X` import 경로만 | ISS-03 | A · B | 묻는다 |
| `bakerydemo/*/migrations/*`의 `wagtail.core` 36줄(8파일) | **import 경로 치환만**(다른 변경 금지) | ISS-03 | A · B | 묻는다 |
| `base/models.py:8,13,14,19,60,129,130,253-277,320,321,356,357` · `blog/models.py:13,16,18,38,82,83,156` · `breads/models.py:7,8,14,127,128,174` · `locations/models.py:10,13,123,169,170` (줄 번호는 `grep`으로 다시 확인함) | 편집 패널 → `FieldPanel`·`wagtail.admin.panels`(**모델 필드 정의는 바꾸지 않는다**) | ISS-04 | A | 묻는다 |
| `bakerydemo/search/views.py:6` | `Query` import 위치 | ISS-05 | A · 검색 | 묻는다 |
| `bakerydemo/templates/includes/head.html:30-31` | `wagtailfontawesome` 태그 제거, 아이콘 CSS를 프로젝트에 포함 | ISS-06 · 07 | C | 묻는다 |
| 새 정적 CSS·글꼴(위치는 분석 후 정함) | 푸터 아이콘 그리기(F-NAV-008) | ISS-07 | C | 분석 후 정함 |
| 새 마이그레이션 `base/0007` · `blog/0004` | 목표 판이 요구하는 변경(`blog/0004`는 현재 판에서도 밀려 있음) | ISS-09 | B | 묻는다 |
| (파일 없음) 이관 절차 | 릴리스를 하나씩, 단계 경로는 P0에서 정함 | ISS-08 | B | 사용자 확인 |
| 분석 후 정함 | 검색 `bread` 6건 맞추기 / 검색어 3건 보존 방법 | ISS-10 · 11 | 검색 · B | 분석 후 정함 |
| `settings/base.py:152`(`USE_L10N`) · `:182`(`INDEX` → `INDEX_PREFIX`) | `CLAUDE.md` 13절이 「확정된 수정 대상」으로 적었으나 `problems.md`에는 없다(시험 이관에서 깨짐이 확인되지 않음) | — | — | **분석 후 정함** |

### 고치지 않을 파일

| 파일 | 이유 |
|---|---|
| `tests/expected/**` | 기대값. 올리는 중 수정 금지(`CLAUDE.md` 금지, `.claude/settings.json`이 막음) |
| `notes/request.md` | 사용자가 쓴 요청서 |
| `.venv/` | 현재 판 기준 환경. 변경 금지 |
| `bakerydemodb`(원본 DB) · `backup/` · `bakerydemo/media/` | 원본 데이터. 조사·테스트는 복사본·테스트 DB에서만 |
| `bakerydemo/base/fixtures/**` | 원본 fixture와 이미지(정답 데이터의 원천) |
| `locations/models.py:185`부터의 `is_open()` 함수 본문 | 화·목 버그를 현재 동작 그대로 고정. 같은 파일의 import 줄만 바꾼다 |
| `bakerydemo/templates/**`(`head.html:30-31` 제외) · `static/js/**` · 기존 CSS | 「화면이 원본과 같다」. 프런트 자산 교체는 판 올리기와 분리(Q3) |
| `requirements/production.txt` · `settings/production.py` · `runtime.txt` · `Dockerfile` | 범위 밖(B9 · B10) |
| `/admin/`을 위한 화면·설정 | 범위 밖(`modeladmin` 그룹은 다시 만들지 않는다) |
| 마이그레이션의 import 줄 밖 | 결정 ④: 경로 치환만 허용 |

## 5. 하지 말 것

`CLAUDE.md` 「제약 및 공통 기준」의 금지 목록을 따른다(여기에 옮겨 적지 않는다). 요약: 올리는 중 테스트·기대값 수정, 테스트 삭제·`skip`·`xfail`, `.venv` 변경, 원본 DB 쓰기, 비밀값·`.env`·`bakerydemodb`·`backup/` 커밋, 한 번에 올리기, 범위 밖 확장. 커밋·태그·push는 사용자가 한다.
