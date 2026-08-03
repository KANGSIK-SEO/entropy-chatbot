# 세 사람이 만드는 FastAPI 챗봇

이 프로젝트는 세 GitHub 계정이 역할을 나누어 연습할 수 있는 작은 챗봇입니다.

## 실행

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

브라우저에서 <http://127.0.0.1:8000>을 엽니다. API 키가 없어도 연습 답변으로 작동합니다.

## 세 계정의 역할

- `kangsikseoul@icloud.com`: 메인테이너, 최종 검토와 병합
- `toolofuture@outlook.com`: 챗봇 API와 AI 기능
- `kstobit@naver.com`: 채팅 화면과 디자인

## 계정별 GitHub 연결

GitHub 비밀번호를 `.env`에 넣지 않습니다. 다음 명령으로 계정별 SSH 키를 만듭니다.

```bash
./scripts/setup_git_accounts.sh
```

출력된 공개키를 각 GitHub 계정에서 `Settings > SSH and GPG keys > New SSH key`에 등록합니다.
개인키(`.pub`이 없는 파일)는 누구에게도 보내지 않습니다.

저장소를 만든 뒤 메인테이너 계정의 GitHub **사용자명**을 넣어 연결합니다.

```bash
git remote add origin git@github-maintainer:깃허브사용자명/chatbot-web.git
git push -u origin main
```

나머지 두 계정은 GitHub 저장소의 `Settings > Collaborators`에서 초대합니다.

초대할 때는 두 계정의 GitHub 사용자명만 필요합니다. 사용자명 입력용 파일은
`config/git-accounts.example.env`이며, 이를 `config/git-accounts.env`로 복사해
사용합니다. 비밀번호는 입력하지 않습니다.

## 작업 브랜치

```bash
git switch -c feature/chat-api
git switch -c feature/chatbot-logic
git switch -c feature/chat-ui
```

세 사람이 실제로 동시에 작업할 때는 같은 폴더를 공유하지 말고 각자 저장소를 복제해서 사용합니다.

## 보안

- `.env`, API 키, 비밀번호는 Git에 올리지 않습니다.
- GitHub는 Git 인증에 계정 비밀번호를 사용하지 않습니다.
- 이미 화면이나 로그에 노출된 비밀번호는 즉시 변경합니다.
