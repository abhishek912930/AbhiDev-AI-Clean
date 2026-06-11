import streamlit as st
import google.generativeai as genai
from PIL import Image
from dotenv import load_dotenv
import os

from auth import login, signup, logout

from database import (
    create_chat,
    get_user_chats,
    save_message,
    get_messages
)

# ==========================
# GEMINI
# ==========================

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel(
    "models/gemini-2.5-flash"
)

# ==========================
# PAGE
# ==========================

st.set_page_config(
    page_title="AbhiDev.AI",
    page_icon="🤖",
    layout="wide"
)

# ==========================
# SESSION
# ==========================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_name" not in st.session_state:
    st.session_state.user_name = None

if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None

# ==========================
# LOGIN
# ==========================

if not st.session_state.logged_in:

    option = st.sidebar.selectbox(
        "Select",
        ["Login", "Signup"]
    )

    st.title("🤖 AbhiDev.AI")

    if option == "Login":
        login()
    else:
        signup()

# ==========================
# DASHBOARD
# ==========================

else:

    user_id = st.session_state.user_id

    # ======================
    # SIDEBAR
    # ======================

    with st.sidebar:

        st.title("🤖 AbhiDev.AI")

        st.success(
            f"Welcome {st.session_state.user_name}"
        )

        if st.button("➕ New Chat"):

            st.session_state.current_chat_id = None
            st.rerun()

        st.divider()

        st.subheader("Chats")

        chats = get_user_chats(user_id)

        for chat in chats:

            if st.button(
                chat[1],
                key=f"chat_{chat[0]}"
            ):

                st.session_state.current_chat_id = chat[0]
                st.rerun()

        st.divider()

        if st.button("🚪 Logout"):
            logout()

    # ======================
    # TITLE
    # ======================

    st.title("🤖 AbhiDev.AI")

    st.write(
        "Ask coding questions and get AI answers."
    )
    # Image uploader: toggleable via plus button beside the input
    if "show_uploader" not in st.session_state:
        st.session_state.show_uploader = False

    # Layout: chat input + small column for the plus button
    cols = st.columns([0.85, 0.15])
    with cols[1]:
        if st.button("➕", key="toggle_uploader"):
            st.session_state.show_uploader = not st.session_state.show_uploader
    # Reserve prompt variable here (will be processed below)
    prompt = None
    with cols[0]:
        prompt = st.chat_input("Ask coding questions...")

    uploaded_image = None
    image = None
    if st.session_state.show_uploader:
        uploaded_image = st.file_uploader(
            "📷 Select image to upload",
            type=["png", "jpg", "jpeg"],
            key="uploader"
        )

        if uploaded_image:
            image = Image.open(uploaded_image)
            st.image(
                image,
                caption="Uploaded Image",
                use_container_width=True
            )

            if st.button("🔍 Analyze Image", key="analyze_image"):
                try:
                    response = model.generate_content([
                        "Explain this image in detail",
                        image
                    ])
                    st.success("Analysis Complete")
                    st.write(response.text)
                except Exception as e:
                    st.error(f"Error: {str(e)}")

    # ======================
    # LOAD OLD CHAT
    # ======================

    messages = []

    if st.session_state.current_chat_id:
        old_messages = get_messages(
            st.session_state.current_chat_id
        )

        for role, content in old_messages:
            messages.append({"role": role, "content": content})

    # ======================
    # SHOW CHAT
    # ======================

    for message in messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # ======================
    # INPUT (handled above in the layout columns)
    # ======================

    if prompt:
        with st.chat_message("user"):
            st.markdown(prompt)

        # Create chat if needed
        if st.session_state.current_chat_id is None:
            title = prompt[:30]
            chat_id = create_chat(user_id, title)
            st.session_state.current_chat_id = chat_id

        chat_id = st.session_state.current_chat_id
        save_message(chat_id, "user", prompt)

        # Generate response (if image present, you could optionally include it)
        try:
            response = model.generate_content(prompt)
            answer = response.text
        except Exception as e:
            answer = f"❌ Error: {str(e)}"

        save_message(chat_id, "assistant", answer)

        with st.chat_message("assistant"):
            st.markdown(answer)

        st.rerun()