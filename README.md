# 아트가드 — 미술품 위조 위험 점검 서비스

작품 사진과 출처 기록을 함께 분석해 위조 위험 신호, 분석 한계, 다음 확인 절차를
제시하는 FastAPI 웹서비스입니다. 사진만으로 진품·가품을 확정하지 않으며 전문 감정을
대체하지 않습니다.

## 주요 기능

- 작품 전체·서명·뒷면 등 사진 1~6장 업로드
- 작가, 작품명, 제작 연도, 재료, 소장 이력 입력
- `gpt-5.6-sol` 원본 해상도 이미지 분석
- API 키가 없을 때 자료 완전성을 점검하는 연습 모드
- 위험 점수와 관찰 근거, 한계, 권장 조치 보고서
- 이미지 형식·개수·크기 검증과 자동 테스트

## 로컬 실행

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

브라우저에서 <http://127.0.0.1:8000>을 엽니다. 실제 AI 분석을 사용하려면 `.env`의
`OPENAI_API_KEY`에 본인의 키를 설정합니다. `.env`는 Git에 올리지 않습니다.

## 3인 GitHub 협업

- `KANGSIK-SEO`: 업로드 API, 보안 검증, 최종 병합
- `toolofuture`: 멀티모달 위험 분석 엔진
- `kangsik10`: 작품 등록 및 분석 보고서 UI

Discussion에서 설계를 합의하고 기능별 브랜치와 Pull Request로 작업합니다.

## 주의

결과는 교육·사전 점검용 정보입니다. 거래, 보험, 법적 판단에는 공인 감정사의 실물
검토와 필요시 안료·섬유·자외선·적외선 검사를 병행해야 합니다.
