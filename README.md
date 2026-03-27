# OpenAI API 챗봇 (Streamlit)

Streamlit으로 만든 OpenAI API 기반 챗봇입니다.

## 로컬 실행

1. 패키지 설치
   ```bash
   pip install -r requirements.txt
   ```
2. `.streamlit/secrets.toml` 파일 생성 후 API 키 입력
   ```toml
   OPENAI_API_KEY = "sk-..."
   ```
3. 실행
   ```bash
   streamlit run app.py
   ```

## Streamlit Community Cloud 배포

1. 이 프로젝트를 GitHub 저장소에 푸시합니다.
2. Streamlit Community Cloud에서 저장소를 선택하고 `app.py`를 엔트리포인트로 지정합니다.
3. 앱의 **Settings -> Secrets**에 아래 값을 등록합니다.
   ```toml
   OPENAI_API_KEY = "sk-..."
   ```
4. 배포를 완료하면 웹에서 챗봇을 사용할 수 있습니다.

## 파일 구성

- `app.py`: 챗봇 메인 앱
- `requirements.txt`: 배포/실행 의존성
- `.streamlit/secrets.toml.example`: 시크릿 설정 예시
