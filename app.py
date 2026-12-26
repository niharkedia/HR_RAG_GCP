import logging
import uuid

import streamlit as st

from src.logger import configure_logging
from src.tracing import check_langsmith_tracing

configure_logging()
check_langsmith_tracing()

st.set_page_config(page_title="HR Policy Assistant",page_icon="👥",)
st.title("HR Policy Assistant")
st.caption("Ask me anything about company HR policy -leave,WFH,notice period and more")

from src import config



def auth_configured()->bool:
    try:
        return bool(st.secrets.get("auth"))
    except Exception:
        return False

if auth_configured():
    if not st.user.is_logged_in:
        st.info("Please log in with your company Google account.")
        st.button("Log in with Google", on_click=st.login,args=("google",))
        st.stop()

    if st.user.email not in config.ALLOWED_EMPLOYEE_EMAILS:
        st.error(f" '{st.user.email}' isn't on the approved employee list.")
        st.button("Log out",on_click=st.logout)
        st.stop()

    st.sidebar.caption(f"logged in as {st.user.email}")
    st.sidebar.button("Log out" , on_click=st.logout)

else:
    st.sidebar.warning("Open local mode - Google login is not configured.")


st.sidebar.caption(f" Safety guardrail :{config.GUARDRAIL_PROVIDER}")

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages=[]

if st.sidebar.button("New conversation"):
    st.session_state.thread_id =str(uuid.uuid4())
    st.session_state.messages =[]
    st.session_state.pop("assistant", None)
    st.rerun()

for messages in st.session_state.messages:
    with st.chat_message(messages["role"]):
        st.markdown(messages["content"])

question = st.chat_input("Ask a question about HR policy...")

if question:
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking...."):
            try:
                from src.pipeline import (
                    INPUT_BLOCKED_MESSAGE,
                    OUTPUT_BLOCKED_MESSAGE,
                    ask,
                    build_hr_assistant,
                )

                if "assistant" not in st.session_state:
                    st.session_state.assistant = build_hr_assistant()

                agent, cache = st.session_state.assistant
                answer = ask(agent, cache, question, thread_id=st.session_state.thread_id)
            except Exception:
                logging.getLogger(__name__).exception("Could not answer an HR policy question")
                st.error("The assistant couldn’t answer right now. Try submitting your question again.")
                st.stop()
        if answer in (INPUT_BLOCKED_MESSAGE,OUTPUT_BLOCKED_MESSAGE):
            st.warning(answer)
        else:
            st.markdown(answer)



    if answer != INPUT_BLOCKED_MESSAGE:
        st.session_state.messages.append({"role":"user","content": question})
        st.session_state.messages.append({"role":"assistant","content": answer})


