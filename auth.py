# auth placeholder
import streamlit as st
from database import register_user, login_user


# ==========================
# SIGNUP PAGE
# ==========================
def signup():

    st.subheader("📝 Create Account")

    name = st.text_input("Full Name")

    email = st.text_input("Email")

    password = st.text_input(
        "Password",
        type="password"
    )

    confirm_password = st.text_input(
        "Confirm Password",
        type="password"
    )

    if st.button("Create Account"):

        if not name or not email or not password:

            st.error("All fields are required")

        elif password != confirm_password:

            st.error("Passwords do not match")

        else:

            success = register_user(
                name,
                email,
                password
            )

            if success:

                st.success(
                    "Account created successfully!"
                )

            else:

                st.error(
                    "Email already exists"
                )


# ==========================
# LOGIN PAGE
# ==========================
def login():

    st.subheader("🔐 Login")

    email = st.text_input("Email")

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        user = login_user(
            email,
            password
        )

        if user:

            st.session_state.logged_in = True

            st.session_state.user_id = user[0]

            st.session_state.user_name = user[1]

            st.success("Login Successful")

            st.rerun()

        else:

            st.error(
                "Invalid Email or Password"
            )


# ==========================
# LOGOUT
# ==========================
def logout():

    st.session_state.logged_in = False

    st.session_state.user_id = None

    st.session_state.user_name = None

    st.rerun()