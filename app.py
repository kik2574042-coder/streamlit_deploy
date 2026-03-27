import streamlit as st
from openai import OpenAI

APP_TITLE = "OpenAI API 챗봇"
DEFAULT_MODEL = "gpt-4o-mini"
SYSTEM_PROMPT = "당신은 친절하고 정확한 한국어 AI 챗봇입니다."

st.set_page_config(page_title=APP_TITLE, page_icon="🤖", layout="centered")
st.title(APP_TITLE)
st.caption("Streamlit + OpenAI API")


def get_client() -> OpenAI:
    api_key = st.secrets.get("OPENAI_API_KEY", "")
    if not api_key:
        st.error(
            "OPENAI_API_KEY가 설정되지 않았습니다. "
            "Streamlit secrets에 API 키를 추가해 주세요."
        )
        st.stop()
    return OpenAI(api_key=api_key)


if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "assistant", "content": "안녕하세요! 무엇을 도와드릴까요?"},
    ]

with st.sidebar:
    st.header("설정")
    model = st.selectbox(
        "모델",
        options=["gpt-4o-mini", "gpt-4.1-mini", "gpt-4.1"],
        index=0,
    )
    temperature = st.slider("창의성(temperature)", 0.0, 1.5, 0.7, 0.1)
    if st.button("대화 초기화"):
        st.session_state.messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "assistant", "content": "대화를 새로 시작했습니다."},
        ]
        st.rerun()


for msg in st.session_state.messages:
    if msg["role"] == "system":
        continue
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("메시지를 입력하세요...")
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    client = get_client()
    with st.chat_message("assistant"):
        with st.spinner("생성 중..."):
            try:
                response = client.chat.completions.create(
                    model=model or DEFAULT_MODEL,
                    messages=st.session_state.messages,
                    temperature=temperature,
                )
                answer = response.choices[0].message.content or "응답이 비어 있습니다."
            except Exception as exc:
                answer = f"오류가 발생했습니다: {exc}"
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
