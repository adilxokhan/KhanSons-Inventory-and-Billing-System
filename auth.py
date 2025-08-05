import streamlit as st
import hashlib


users = {
    "admin": "81dc9bdb52d04dc20036dbd8313ed055",  
    "manager": "c8837b23ff8aaa8a2dde915473ce0991",  
}

def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()

def check_login(username, password):
    return username in users and users[username] == hash_password(password)

def login_ui():
    st.markdown("""
    <style>
    body, .stApp {
        background-color: #1e1e1e;
        color: white;
    }

    label {
        color: white !important;
    }

    .background {
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        z-index: -1;
        overflow: hidden;
        background-color: #1e1e1e;
    }

    .bubble {
        position: absolute;
        bottom: -100px;
        width: 40px;
        height: 40px;
        background: rgba(0, 0, 139, 0.2); /* dark blue floating bubble */
        border-radius: 50%;
        animation: rise 20s infinite ease-in;
    }

    @keyframes rise {
        0% {
            transform: translateY(0) scale(1);
            opacity: 1;
        }
        100% {
            transform: translateY(-1200px) scale(0.5);
            opacity: 0;
        }
    }

    .branding-text {
        position: fixed;
        top: 50%;
        right: 30px;
        transform: translateY(-50%);
        font-size: 32px;
        font-weight: bold;
        color: white;
        z-index: 1000;
        opacity: 0.2;
        font-family: 'Segoe UI', sans-serif;
        writing-mode: vertical-rl;
        text-orientation: upright;
    }

    .logo-box {
        display: flex;
        align-items: center;
        justify-content: flex-start;
        margin-bottom: 20px;
    }

    .logo-circle {
        width: 60px;
        height: 60px;
        border-radius: 50%;
        background-color: white;
        margin-right: 15px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
    }

    .logo-text {
        font-size: 18px;
        font-weight: bold;
        color: white;
        transform: rotate(-5deg);
        line-height: 1.2;
    }

    .css-1x8cf1d edgvbvh3 {
        color: red !important;
    }

    .stButton > button {
        background-color: transparent;
        border: 2px solid red;
        color: red;
        padding: 8px 16px;
        font-weight: bold;
        transition: 0.3s;
    }

    .stButton > button:hover {
        background-color: red;
        color: white;
    }

    </style>

    <div class="background">
        <div class="bubble" style="left: 10%; animation-duration: 12s;"></div>
        <div class="bubble" style="left: 30%; animation-duration: 18s;"></div>
        <div class="bubble" style="left: 50%; animation-duration: 15s;"></div>
        <div class="bubble" style="left: 70%; animation-duration: 22s;"></div>
        <div class="bubble" style="left: 90%; animation-duration: 17s;"></div>
    </div>

    <div class="branding-text">Khan Sons</div>

    <div class="logo-box">
        <div class="logo-circle">🛒</div>
        <div class="logo-text">🐾<br>Khan<br>Sons</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<h2 style='text-align: center; color: white;'>🔒 Secure Login</h2>", unsafe_allow_html=True)

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if check_login(username, password):
            st.session_state["logged_in"] = True
            st.success("Login successful")
            st.rerun()
        else:
            st.error("Invalid credentials")