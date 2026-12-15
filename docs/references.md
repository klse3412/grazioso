# 참조 문서·MCP 조사 보고서 — bakerydemo 현대화

작성일: 2026-12-15 · 상태: 초안(사용자 판단 대기) · 작성: 분석과 근거 기반 추천만 했고, 설치·적용은 하지 않았다.

## 0. 결론 (두괄식)

1. **필수 설치 MCP는 없다.** 공식 문서(Wagtail·Django·Python·Pillow)와 `python -Wa`, `uv`, `pip-audit`만으로 모든 단계를 지원할 수 있다. 화면 확인은 이미 연결된 `claude-in-chrome`으로 된다.
2. **공식 문서가 "한 번에"와 충돌한다.** Wagtail과 Django 모두 "한 번에 한 릴리스씩 올려라"고 권고한다. 우리 목표 설계(목표 판으로 한 번에)와 다르다. 아래 「판단 필요 1」에서 정해 주세요.
3. **우리 코드에 걸리는 곳을 이미 찾았다.** 제거된 설정과 옛 import가 7곳 있다(아래 「코드에서 이미 확인된 걸림 지점」).

## 1. 판단이 필요한 것 (지침 충돌·모호함 → CLAUDE.md 규칙에 따라 질문)

| # | 사항 | 근거 | 추천 |
|---|---|---|---|
| 1 | **한 번에 올릴까, 릴리스를 하나씩 올릴까** | Wagtail Upgrading 가이드: 한 번에 한 feature release씩 올리라고 권고(깨진 버전을 특정할 수 있고, deprecation 경고가 다음 변경을 알려 주고, 스키마 변경이 쌓이면 `makemigrations`가 실패할 수 있음). Django 업그레이드 가이드도 단계별이 "usually easier"라고 한다 | **단계별 + 중간 기준점 태그.** 테스트는 처음 한 번만 만들고 모든 단계가 같은 테스트로 통과해야 한다(테스트 고정 원칙은 그대로). "한 번에"는 가상환경 목표 판 설치가 아니라 최종 결과로 해석 |
| 2 | **Django 6.0 vs 6.1** | Wagtail 8.1은 Django 5.2·6.0·6.1을 지원. Django 6.0은 일반 지원이 2026-08-04에 끝나 보안·데이터 손실 수정만 2027-04까지 받는다. 6.1은 출시됨(일반 지원 2027-04까지) | **6.1.** 완료 조건의 "Django 6"에 부합 |
| 3 | v2 API가 곧 폐기 예정 | Wagtail 8.1 릴리스 노트: v2 API는 8.1에서는 그대로, 8.2부터 deprecation 경고, 9.0에서 제거 | 이번엔 v2를 그대로 지킨다(요청서 범위). 9.0 이후 별도 과제로 기록 |
| 4 | Wagtail 공식 에이전트 스킬 도입 여부 | 8.1에서 공식 제공(5종, 업그레이드용 `wagtail-upgrade` 포함). 설치 명령은 저장소(`wagtail/agent-skills`)에 있고 아직 읽지 않음 | 우선 키트의 `upgrade-wagtail`을 쓰고, 공식 스킬은 저장소를 읽어 비교한 뒤 결정 |

**결정(2026-12-15)**: 1·2·3·4 모두 추천대로 확정했다(단계별 올림 / Django 6.1 / v2 API 그대로 / 공식 스킬은 비교 후 결정). `CLAUDE.md` 5절·12절·13절에 반영했다.

## 2. 목표 판 사실 (공식 문서 기준)

| 항목 | 내용 | 출처 |
|---|---|---|
| Wagtail 8.1 | 2026-11-02 출시. Django 5.2·6.0·6.1, **Python 3.11–3.15** | [Upgrading](https://docs.wagtail.org/en/stable/releases/upgrading.html), [8.1 노트](https://docs.wagtail.org/en/stable/releases/8.1.html) |
| 8.1 업그레이드 고려 | Python 3.10 지원 제거 / `ajax_template` 페이지가 `X-Requested-With`로 구분 / 사이트맵이 모든 로케일 포함 / 내부 admin API 교체 | [8.1 노트](https://docs.wagtail.org/en/stable/releases/8.1.html) |
| 8.0 업그레이드 고려 | 6.4–7.3에서 deprecated된 기능 제거(`WAGTAILSEARCH_BACKENDS`의 `INDEX`→`INDEX_PREFIX` 등) / AVIF·WebP가 기본으로 PNG 변환되지 않음 | [8.0 노트](https://docs.wagtail.org/en/stable/releases/8.0.html) |
| Django 6.0 | Python **3.12 이상**만 지원. `DEFAULT_AUTO_FIELD` 기본이 BigAutoField, 메일 API 일부 변경 | [6.0 노트](https://docs.djangoproject.com/en/6.0/releases/6.0/) |
| Pillow | Pillow 12: Python 3.10–3.14 / **Pillow 13: 3.11–3.15**. Willow(Wagtail 이미지 라이브러리) main은 `pillow>=13` 요구(릴리스 버전은 미확인) | [Python support](https://pillow.readthedocs.io/en/stable/installation/python-support.html), [Willow](https://github.com/wagtail/Willow/blob/main/pyproject.toml) |
| Python 3.12 | `distutils`·`imp`·`asyncore` 제거, venv에 setuptools·pkg_resources가 기본 포함되지 않음 | [3.12 What's New](https://docs.python.org/3.12/whatsnew/3.12.html) |

## 3. 코드에서 이미 확인된 걸림 지점 (grep 실측)

| 위치 | 내용 | 근거 |
|---|---|---|
| `settings/production.py:92` | `STATICFILES_STORAGE`: Django 5.1에서 제거 | [Deprecation timeline](https://docs.djangoproject.com/en/6.0/internals/deprecation/) |
| `settings/production.py:101` · `:110` | `DEFAULT_FILE_STORAGE`: Django 5.1에서 제거 | 같은 문서 |
| `settings/base.py:152` | `USE_L10N`: Django 5.0에서 제거 | 같은 문서 |
| `settings/base.py:182` | 검색 설정의 `'INDEX'`: Wagtail 8.0에서 `INDEX_PREFIX`로 바뀜 | [8.0 노트](https://docs.wagtail.org/en/stable/releases/8.0.html) |
| `urls.py:9` · `base/models.py:16-17` · `blog/models.py:14-15` · `breads/models.py:10-11` · `search/views.py:5` · `settings/base.py:60` | `wagtail.core` 경로 import와 앱. 8.1에서의 상태는 **미확인**(7.x 이전 노트를 읽지 않음) | 단계별로 노트를 읽어 확인 |
| `base/blocks.py` · `base/models.py` · `*/models.py` 등 | `StreamFieldPanel` · `ImageChooserPanel` · `wagtail.admin.edit_handlers` 사용. 제거 시점 **미확인** | 단계별 노트에서 확인 |
| `settings/base.py:57` | `wagtail.contrib.modeladmin` 사용. 8.1 존속 여부 **미확인** | 단계별 노트에서 확인 |

## 4. 워크플로우 단계별 참조

표기: **[확인]** = 에이전트가 해당 페이지를 직접 읽고 보고한 내용 / **[미확인]** = 읽지 않음.

### 4-1. 체크리스트 설계 (`notes/keep.md`)
- **Wagtail 8.0·8.1 릴리스 노트의 Upgrade considerations** [확인] — https://docs.wagtail.org/en/stable/releases/8.1.html · .../8.0.html
  - 이유: 새 판에서 동작이 바뀌는 곳(사이트맵 로케일, 이미지 변환, 설정 이름)을 기능 목록의 ★ 후보로 삼는다.
- **Wagtail API v2 사용법** [확인] — https://docs.wagtail.org/en/stable/advanced_topics/api/v2/usage.html
  - 이유: `/api/v2/pages/`의 필터(`type`·`fields`·`child_of`·`locale`)가 문서화돼 있어 F-API 기능의 기대 범위를 정할 때 쓴다.
- **Wagtail forms 문서** [확인] — https://docs.wagtail.org/en/stable/reference/contrib/forms/index.html
  - 이유: 제출 내용이 DB에 저장돼 관리자에서 조회된다고 설명한다(F-FORM-004 근거). `FormSubmission` 모델 이름은 이 페이지에 없다.
- MCP: 없음.

### 4-2. 테스트 구축 기준 설계 (`CLAUDE.md` 8절)
- **Django 테스트 도구(test client · TestCase · 설정 덮어쓰기 · 보낸 메일 확인)** [확인] — https://docs.djangoproject.com/en/6.0/topics/testing/tools/
  - 이유: 화면·폼·API를 외부에서 요청해 결과만 검증하는 Given–When–Then 기준과 맞는다. 6.0의 메일 API 변경이 메일 테스트에 영향을 줄 수 있다.
- **Django 테스트 개요** [확인] — https://docs.djangoproject.com/en/6.0/topics/testing/overview/
  - 이유: `python -Wa manage.py test`로 deprecation 경고를 켜 실행하라는 공식 안내가 있다. 하네스의 기본 실행 방식으로 삼는다.
- **`subTest`(파이썬 표준 unittest)** [미확인] — https://docs.python.org/3/library/unittest.html
  - 이유: Django 문서에는 `subTest` 설명이 없다. 정답 데이터셋 한 줄을 한 행으로 만드는 설계의 근거로 쓰려면 이 문서를 읽어야 한다.
- MCP: 없음.

### 4-3. 실제 테스트 구축 (`tests/`)
- **Wagtail 테스트 문서** [확인] — https://docs.wagtail.org/en/stable/advanced_topics/testing.html
  - 이유: `WagtailPageTestCase`의 `assertPageIsRenderable`(렌더링 확인)과 `form_data` 도우미(`nested_form_data`·`streamfield`·`inline_formset`)로 페이지·문의 폼 테스트 데이터를 만든다.
- **Django test client** [확인] — 위 4-2와 같은 문서
  - 이유: `response.context`, 상태 코드, 리다이렉트로 F-BLOG-005(302), F-NAV-007(404)을 확인한다.
- **MCP — `claude-in-chrome`(이미 연결됨)**
  - 이유: ☰ 모바일 메뉴(F-NAV-003)와 지도(F-LOC-004)는 자동 테스트가 어려워 사람 확인 항목인데, 이 도구로 좁은 창에서 눈으로 확인하고 스크린샷을 남길 수 있다.

### 4-4. 체크리스트 기반 기능–코드–테스트 매핑 (`notes/FEATURE_MAP.md`, `tests/features.yaml`)
- **공식 문서: 해당 없음.** Wagtail·Django가 매핑 방식을 제공하지 않는다. 근거는 코드다(`urls.py`, `api.py`, 앱별 `models.py`·`templates/`).
- **Django 테스트 개요의 테스트 선별 실행**(`manage.py test <라벨>`) [확인: 개요 페이지 읽음, 라벨 선별 문구는 미확인] — https://docs.djangoproject.com/en/6.0/topics/testing/overview/
  - 이유: 바뀐 파일의 기능 테스트만 먼저 돌리는 선별 실행의 기반이다.
- MCP: 없음.

### 4-5. 하네스 구축 완료 후 (기준점 확정)
- **Django 업그레이드 가이드** [확인] — https://docs.djangoproject.com/en/6.0/howto/upgrade-version/
  - 이유: 새 가상환경 사용, 현재 판의 deprecation 경고 먼저 해결, 업그레이드 후 전체 테스트라는 순서가 우리 기준점 절차와 같다.
- **Wagtail Upgrading 가이드** [확인] — https://docs.wagtail.org/en/stable/releases/upgrading.html
  - 이유: 업그레이드 전 **DB 백업**과 `makemigrations`·`migrate` 순서를 명시한다(기준점의 DB 복사 근거).
- **uv** [확인] — https://docs.astral.sh/uv/pip/ · .../environments/ · .../compile/
  - 이유: `uv venv`로 `.venv-target`(3.12)을 만들고, `uv pip compile`·`uv pip sync`로 목표 판 목록을 고정한다. 이미 설치돼 있다.
- **pip-audit** [확인] — https://pypi.org/project/pip-audit/
  - 이유: 현재 판의 알려진 취약점 수를 기준점에 기록하고, 올린 뒤 같은 명령으로 줄었는지 비교한다. 정적 코드 분석기가 아니라 설치 목록 검사기다.
- MCP: 없음.

### 4-6. 안전한 이관을 위한 단계별 수정 워크플로우
- **Wagtail 릴리스 노트(단계별 각각의 Upgrade considerations)** [확인: 8.0·8.1만] — https://docs.wagtail.org/en/stable/releases/
  - 이유: 올릴 때마다 해당 릴리스 노트를 먼저 읽고 제거된 기능·이름 변경을 코드에 반영한다. 7.x 이하는 아직 읽지 않았다.
- **Django 6.0 노트 + Deprecation timeline** [확인] — https://docs.djangoproject.com/en/6.0/releases/6.0/ · .../internals/deprecation/
  - 이유: 우리 설정의 `STATICFILES_STORAGE`·`DEFAULT_FILE_STORAGE`·`USE_L10N`이 이미 제거 목록에 있어 수정 대상으로 확정된다.
- **Python 3.12 What's New** [확인] — https://docs.python.org/3.12/whatsnew/3.12.html
  - 이유: venv에 setuptools가 기본 포함되지 않는다. 기준 목록의 `setuptools==81.0.0`과 `pkg_resources` 의존(`wagtailfontawesome`)이 어떻게 달라지는지 이 문서로 확인한다.
- **Pillow Python support · Deprecations** [확인] — https://pillow.readthedocs.io/en/stable/installation/python-support.html · .../deprecations.html
  - 이유: 현재 Pillow 9.5.0은 Python 3.12 설치 파일이 없다. 이미지 변환(F-PAGE-004) 영향 범위를 이 문서로 점검한다.
- **Wagtail llms.txt와 `.md` 접미사** [확인] — https://docs.wagtail.org/en/latest/llms.txt · 페이지 주소 뒤에 `.md`
  - 이유: 설치 없이 최신 문서를 에이전트에게 정확히 읽히는 공식 방법이다(Wagtail 8.1이 내 학습 시점 이후라 특히 유용).
- **Wagtail 공식 에이전트 스킬**(`wagtail-upgrade` 포함) [확인: 소개 페이지만] — https://wagtail.org/ai/agent-skills-for-developers/ · https://github.com/wagtail/agent-skills
  - 이유: 업그레이드 자동화 스킬이 있다. 저장소 설치 안내와 스킬 내용은 아직 읽지 않았다(검토 후 도입 결정).
- **`django-upgrade`**(커뮤니티, 개인 메인테이너) [확인: 소개만] — https://github.com/adamchainz/django-upgrade
  - 이유: 새 Django 버전에 맞게 코드를 자동으로 고쳐 준다. 설치·실행 명령은 읽지 못했고, 실행 후 diff 검토가 필요하다.
- MCP: **Context7**(선택) — https://github.com/upstash/context7 (소유: upstash, MIT)
  - 이유: 버전별 라이브러리 문서를 에이전트에 넣어 준다. 다만 등록 문서는 커뮤니티 기여물이라 정확성이 보장되지 않고 API 키가 필요하다. Wagtail은 공식 llms.txt가 더 믿을 만하다.

### 4-7. 코드 리뷰 설계
- **릴리스 노트의 Upgrade considerations를 리뷰 체크리스트로 재사용** [확인] — 4-6의 Wagtail·Django 노트
  - 이유: "노트의 항목을 하나씩 코드에서 찾아 반영했는가"를 리뷰 기준으로 삼으면 누락을 줄인다.
- **`python -Wa manage.py test`의 경고 0건 확인** [확인] — https://docs.djangoproject.com/en/6.0/howto/upgrade-version/
  - 이유: 남은 deprecation 경고가 다음 릴리스에서 깨질 곳을 알려 준다. 리뷰 종료 조건으로 삼는다.
- **키트의 `code-review` 스킬**(`..\optional-skills\code-review`) — 설치 시 `..\optional-skills\install.md` 규칙을 따른다
  - 이유: 이미 이 실습에서 쓰도록 준비된 스킬이다. 용어집·이슈 트래커는 없으니 건너뛰고, 스펙은 `notes/request.md`와 기준점 태그를 쓴다.
- MCP: 없음.

## 5. MCP·도구 평가

| 대상 | 출처 | 추천 | 이유 |
|---|---|---|---|
| `claude-in-chrome` | 이 세션에 이미 연결 | **사용** | 화면·콘솔·네트워크 확인. 별도 설치 없음 |
| Context7 MCP | upstash(공식 저장소) | 선택 | 문서가 커뮤니티 기여물, API 키 필요. 공식 llms.txt로 대체 가능 |
| Playwright MCP | Microsoft | **비추천** | 하는 일이 `claude-in-chrome`과 겹친다. README가 보안 경계가 아니라고 밝히고, 임의 JS를 실행하는 도구가 있다 |
| Chrome DevTools MCP | ChromeDevTools(Google) | **비추천** | 하는 일이 겹친다. 사용 통계 수집이 기본 켜짐 |
| `wagtail-mcp` | PyPI, 출처 불명확 | **비추천** | 자체 소개가 "early vibe-coded prototype", 개발 단계 Alpha, Wagtail 8.0 이상 v3 API용. 콘텐츠 관리용이라 마이그레이션과 무관. 소유 표시와 달리 저장소 링크가 자리표시자 |
| `pip-audit` | PyPA | **사용** | 취약점 수 기준점과 사후 비교 |
| `uv` | Astral | **사용** | 이미 설치됨. 가상환경·목록 고정 |
| `django-upgrade` | 커뮤니티 | 선택 | 자동 재작성이므로 사용 시 diff 검토 필수 |

## 6. 적용 시 할 일 (지시를 받으면 실행)

1. `CLAUDE.md`에 「워크플로우 참조」 절을 추가해 4절의 단계별 URL을 그대로 옮기고, "설계는 이 URL을 기준으로 한다"는 규칙을 적는다.
2. 선택한 MCP만 설치한다(설치 전 명령과 범위를 사용자에게 보여 주고 확인받는다). 현재 설치 추천 MCP는 없다.
3. 판단 필요 1~4의 결정을 `CLAUDE.md`(5절 단계, 12절 질문)에 반영한다.

## 7. 한계

- 이 보고서의 [확인]은 조사 에이전트가 페이지를 읽고 보고한 내용이다. 일부 페이지는 요약 도구를 거쳤고, 원문이 아닌 요약인 부분은 보고에서 표시한 대로 보수적으로 썼다.
- Wagtail 3.x–7.x 릴리스 노트와 `wagtail/agent-skills` 저장소 본문, `subTest` 문서, `django-upgrade` 설치 명령은 읽지 않았다.
- 이 파일을 읽는 에이전트는 [미확인] 항목을 사실로 쓰지 말고 먼저 해당 문서를 읽어야 한다.
