# eum-jium.github.io

`https://eum-jium.github.io/` 도메인 루트 저장소.

- `app-ads.txt` — AdMob 앱 인증용. 계정(pub-7185555691625318)의 모든 앱이 이 파일 하나로 커버된다.
  앱스토어·플레이 등록정보의 웹사이트 도메인이 이 도메인이어야 구글이 찾는다.
- `privacy/` — 앱 공통 개인정보처리방침(`privacy/index.html`)과 지원 페이지(`privacy/support/`).
  주소는 `https://eum-jium.github.io/privacy/` 그대로다. 2026-10-18 에 따로 있던 `Eum-Jium/privacy`
  프로젝트 페이지를 이력째 이 저장소로 옮기고 그 리포는 지웠다. 앱스토어·플레이 콘솔 링크는 바뀌지 않는다.
- `AI-seminar/` — 2026-12-06 꿈이있는교회 특강 「AI : 존재인가 도구인가?」 발표 화면. 주소는 `https://eum-jium.github.io/AI-seminar/`.
  `config.js` 의 `prefill`·`sheet` 두 줄을 채우면 청중 휴대폰이 발표 화면을 따라오고 답을 보낼 수 있다. 비워 두면 혼자 넘기는 화면으로만 열린다.
- `tuner/` — 기타 · 바이올린 · 첼로 · 트럼펫 튜너. 주소는 `https://eum-jium.github.io/tuner/`. 열면 바로 돌아가는 웹 버전(`index.html`)과
  안드로이드 설치 파일(`tuner-0.7.apk`, 정식 서명)이 있다. 둘 다 `mystudio/instrument-tuner` 에서 만든 것의 사본이다 —
  여기서 고치지 말고 거기서 고쳐 다시 복사한다.
  `tuner/support/` 는 App Store 등록정보의 지원 URL 로 쓰는 안내 페이지다 (이 저장소에만 있다).
- `tennis/` — 테니스 시즌 캘린더. 주소는 `https://eum-jium.github.io/tennis/`. 연간 대회 일정과 남녀 1~20위 선수의 출전 대회 · 대진표를 보는 웹 페이지(`index.html`)와
  안드로이드 설치 파일(`tennis-1.0.apk`, 정식 서명)이 있다. 둘 다 `mystudio/tennis-schedule` 에서 만든 것의 사본이다 —
  여기서 고치지 말고 거기서 고쳐 다시 복사한다. 안드로이드 앱은 화면을 품지 않고 **이 주소를 그대로 불러온다** — 페이지만 바꿔 올리면 앱도 바뀌니,
  APK 는 껍데기(`tennis-schedule/android`)를 고쳤을 때만 새로 올린다. 그래서 이 주소(`/tennis/`)는 옮기지 않는다.
  (아이폰 앱은 페이지를 앱 안에 품어서, 여기를 바꿔도 아이폰 앱은 그대로다.)
  `tennis/support/` 는 App Store 등록정보의 지원 URL 로 쓰는 안내 페이지다. 원본은 `tennis-schedule/ios/support.html` — 거기서 고쳐 다시 복사한다.
- `subtitle/` — 들리는 대로 영어 자막. 주소는 `https://eum-jium.github.io/subtitle/`. PC 스피커 소리를 받아 적어 화면 위에 영어 자막으로 띄우는
  윈도우용 프로그램의 안내 페이지(`index.html` — 사양 · 설치 · 쓰는 법)와 내려받기 묶음(`english-subtitle-1.0.zip`)이 있다. 무료.
  묶음은 `mystudio/english-subscription` 의 `app.py` · `engine.py` · `requirements.txt` · `install.bat` · `subtitle.bat` · `README.md` 여섯 파일이다 —
  여기서 고치지 말고 거기서 고쳐 다시 묶는다. 기록(`logs/`) · 설정 · 힌트 파일은 넣지 않는다. `demo.png` 는 자막 모양을 그린 예시 그림이다(화면 캡처 아님).
- `vocab/` — 52주 영단어(TOEIC · IELTS, 난이도 하 · 중 · 상). 주소는 `https://eum-jium.github.io/vocab/`. 웹판(`index.html` · `courses.js`)만 있고 무료 · 광고 없음.
  `mystudio/english-study-app` 의 스토어 판(`dist/store/`) 사본이다 — 여기서 고치지 말고 거기서 `tools/build_courses.py` 로 다시 만들어 복사한다.
  내용은 전부 새로 쓴 것이다. 책에서 온 개인용 판(1100 단어, `words.js`)은 저작권 때문에 올리지 않는다(12/7 에 `words/` 로 올렸다가 내림).
  스토어 등록이 끝나면 홈 목록에 App Store · Google Play 링크를 더한다.
- `hwpx/` — HWPX 보고서 만들기. 주소는 `https://eum-jium.github.io/hwpx/`. 방문자가 자기 Claude(Anthropic) 또는 OpenAI API 키를 넣으면
  AI 가 원고를 쓰고, 공개 엔진 `Eum-Jium/hwpx-reporter`(MIT)를 브라우저 안 파이썬(Pyodide 0.27.7, `hwpx/pyodide/`)으로 돌려 `.hwpx` 를 찍는다.
  오른쪽 작업창은 rhwp(@rhwp/core 0.9.2, MIT, `hwpx/rhwp/`)로 한/글 쪽을 그린다. 서버 없음 · 키는 방문자 브라우저에만. `engine.zip` 은 hwpx-reporter 의 스킬 빌드(`skill/build_skill.py`) 산물 중 렌더·재기 부분과
  다리 파일 `bridge.py` 를 묶은 것이다 — 엔진을 고치려면 hwpx-reporter 에서 고쳐 다시 묶는다.
- `index.html` — 첫 화면. 만든 앱 · 프로그램을 카드로 보여 준다(지금 써 볼 수 있는 것 · 영상으로 보기 · 준비 중). `img/` 는 카드 아이콘이다.
- `photo/` — 사진파일 변환기(HEIC/HEIF/JPG/PNG → JPG, 자르기 · 일괄 변환 · ZIP). 주소는 `https://eum-jium.github.io/photo/`.
  원본은 `C:\mypc-care\보관\photo-converter.html` 한 파일이고 `index.html` 로 옮겼다. HEIC 를 브라우저에서 풀려고 `heic2any.min.js`(MIT, 0.0.4)를 옆에 둔다.
  외부로 보내는 요청은 없다.
- `bangul/` — 톡톡 방울이(K-water 로비 AI 안내 키오스크) 소개 영상 `bangul.mp4`(720p) · `poster.jpg`. 키오스크는 사내 서버가 있어야 돌아서 웹에는 영상만 둔다.
  본관 안내도 · 층 · 점심 화면은 영상에 넣지 않는다.
- `dam/` — 댐 물 사정 판. 주소는 `https://eum-jium.github.io/dam/`. 톡톡 방울이 키오스크(`kwater-kiosk/tokbang-kiosk`)의 실시간 물 정보 화면 가운데
  댐 수위 · 예년 대비 저수량 · 가뭄단계를 떼어 온 것이다(키오스크의 `dam.py` · `drymw.py` · `drought.py` 를 `dam/fetch.py` 하나로 옮김).
  자료는 K-water MyWater MCP 서버(`https://mcp.naru.build/mcp`, 키 없음)에서 GitHub Actions(`.github/workflows/dam-data.yml`)가 하루 세 번
  (한국 시간 07:10 · 13:10 · 19:10) 받아 `dam/data.json` 으로 커밋한다. 페이지는 그 파일만 읽어서 방문객마다 MyWater 를 부르지 않는다.
  예년 대비 · 가뭄단계는 일자료라 그날 첫 번에만 받는다. 손으로 돌리려면 Actions 의 dam-data → Run workflow.
  `dam/curves/` 는 2025 댐용수공급조정기준(9차) 단계별 저수량 곡선(15개 댐), `dam/dams.json` 은 38곳 목록 · 자리 · 제원(수문제원현황 2024-12-31),
  `dam/korea_map.json` 은 시도 경계(southkorea-maps). 출처 링크와 MyWater 브랜드 문구는 페이지 아래에 늘 보인다(MyWater 연계 조건).
