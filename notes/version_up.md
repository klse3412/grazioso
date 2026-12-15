# 2026-12-15 로컬 SQLite 업그레이드 검토

사용자가 이번 작업에 한해 단계별 업그레이드를 대신해 직접 이관을 요청했다.
비교 기준은 기능 테스트를 완성한 `8939247`이다. `legacy-start`와 원래 가상환경은 유지한다.
목표 환경은 Python 3.12.16, Wagtail 8.1.1, Django 6.1.4다.
개발 서버는 `.venv-target\Scripts\python.exe manage.py runserver 8040`으로 시작한다.
운영 설정과 Docker는 이번 범위에서 제외했다.

## 변경 및 검증 범위

| 대상 | 변경 이유 |
|---|---|
| requirements/base.txt, settings/base.py, settings/dev.py | 의존성 고정, 앱 등록과 검색 설정 갱신, DB 복사본 지정용 BAKERY_DB, 개발용 JS 형식 및 이미지 캐시 분리 |
| base/blocks.py, 네 앱의 models.py, navigation_tags.py, urls.py, 기존 마이그레이션 8개 | 패널과 Wagtail 모듈 경로 변경. 기존 마이그레이션은 경로만 치환 |
| base/wagtail_hooks.py | 제거된 관리 메뉴 그룹 정리. 스니펫 등록은 유지 |
| base/apps.py | 이전 모델 경로와 문의 JSON 문자열 읽기 호환. Wagtail의 get_data와 저장 후 재조회도 복사본에서 확인 |
| load_initial_data.py | 예제 파일을 그대로 두고 로딩 시 언어, 권한, 검색 모델을 새 형식으로 변환 |
| base/0007, blog/0004 | 폼과 태그 필드의 마이그레이션 반영 |
| base/0008 | 이전 검색 테이블 삭제 전에 검색어와 일별 조회수 복사. 권한이 중복 생성되기 전에 기존 ID를 유지하며 이름 변경 |
| search/views.py, search/legacy.py, api.py | 구 SQLite 검색에서 공개 이미지와 페이지의 ID가 겹쳐 발생하던 결과 유지. API 찾기 리다이렉트의 빈 물음표 제거 |
| includes/head.html, static/css 및 static/fonts의 Font Awesome 파일 | 기존 글꼴과 화면에 쓰는 아이콘 규칙을 프로젝트에서 제공 |

## 첫 리뷰 · review-diff

ISS-01~11 검토 결과 필수 수정 없음. 변경 31개 파일에서 테스트 차이가 없었다.
독립 실행 결과는 `Ran 55 tests in 21.834s`, `OK`였다.
이관 복사본의 데이터 보존 및 추가 검색어의 API 정렬을 확인 대상으로 남겼다.

## Standards

두 번째 리뷰에서 문서와 설정 2건, 유지보수 의견 1건이 나왔다.
이번 직접 이관 결정을 이 문서에 기록하고 USE_L10N을 제거했으며 INDEX_PREFIX를 적용했다.
호환 경로 등록과 문의 데이터 처리도 별도 함수로 분리했다.

## Spec

확정된 기능 누락이나 범위 확장은 없었다. 검색 관련도 정렬 우려 1건을 추가 검증했다.
기존 서버와 이관 복사본의 페이지 API에서 bread, Iceland, sourdough, baguette,
baking, cake, rye, wagtail을 각각 전체와 limit=2로 조회했다. 16건 모두 응답과 순서가 일치했다.
기존 SQLite 구현도 검색된 ID로 원래 페이지 쿼리를 다시 걸렀다.

## 이관 순서

1. 기존 SQLite 파일을 프로젝트 내 Git 제외 폴더 `backup/`에 백업한다.
2. 새 환경에서 BAKERY_DB를 복사본으로 지정해 `manage.py migrate --noinput`과 `manage.py update_index`를 실행한다.
3. `manage.py check`, `manage.py makemigrations --check --dry-run`, `manage.py test`를 실행한다. 모바일 테스트에는 Edge 또는 Chromium이 필요하다.
4. 복사본의 API 15건, 데이터, 외래 키와 SQLite 무결성을 대조한다. 실제 이관은 전체 테스트 통과 후 기존 서버를 중지하고 새 백업을 만든 뒤 진행한다.
5. 이전 검색 테이블이 삭제되므로 되돌릴 때는 역마이그레이션 대신 보존한 DB와 해당 버전의 코드를 함께 복원한다.

## 완료 기록

리뷰 반영 후 `Ran 55 tests in 21.197s`, `OK`. 마이그레이션 누락과 시스템 검사 오류는 없었다.
서버 중지 후 원본과 백업의 SHA-256이 일치했다. 최신 백업에서 직접 이관하고 인덱스를 다시 만든 뒤 검증된 파일로 실제 DB를 교체했다.
교체 후 SQLite 무결성과 외래 키 검사, 페이지 31개, 이미지 37개, 문의 항목 5개와 제출 1건, 검색어 3건과 일별 조회 3행, 권한 연결을 다시 대조했다.
두 개발 서버에서 홈 200과 API 30건을 확인했다. Edge에서 푸터 아이콘 3개가 표시됐다. 외부 지도 그림은 확인하지 않았다.
