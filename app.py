# frontend/app.py
import streamlit as st
import requests

BACKEND_URL = "http://localhost:8000"  # Change if your backend runs elsewhere

def save_token(token):
    st.session_state['token'] = token

def get_token():
    return st.session_state.get('token')

def login():
    st.subheader("Login")
    username = st.text_input("Username", key="login_user")
    password = st.text_input("Password", type="password", key="login_pass")
    if st.button("Login"):
        try:
            response = requests.post(f"{BACKEND_URL}/login", params={"username": username, "password": password})
            if response.status_code == 200:
                token = response.json()['access_token']
                save_token(token)
                st.success("Login successful!")
            else:
                st.error(response.json()["detail"])
        except Exception as e:
            st.error(f"Error: {str(e)}")

def register():
    st.subheader("Register")
    username = st.text_input("New Username", key="reg_user")
    password = st.text_input("New Password", type="password", key="reg_pass")
    if st.button("Register"):
        try:
            response = requests.post(f"{BACKEND_URL}/register", params={"username": username, "password": password})
            if response.status_code == 200:
                st.success("Registration successful! Please login.")
            else:
                st.error(response.json()["detail"])
        except Exception as e:
            st.error(f"Error: {str(e)}")

def fetch_history():
    token = get_token()
    if token:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BACKEND_URL}/history", headers=headers)
        if response.status_code == 200:
            return response.json()
    return []

def send_message(message):
    # Here you would normally call your chat API endpoint.
    # For demonstration, echoing message.
    
    # Example POST to /chat endpoint (implement in backend):
    token = get_token()
    if not token:
        st.error("Please login first!")
        return None
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/chat",
            json={"message": message},
            headers=headers
        )
        if response.status_code == 200:
            return response.json().get("response")
        else:
            return f"Error: {response.json().get('detail', 'Unknown error')}"
    except Exception as e:
        return f"Exception during request: {e}"

def main():
    st.title("Knowledge-Based Chatbot")

    if "token" not in st.session_state:
        st.session_state.token = None

    if st.session_state.token is None:
        tab = st.tabs(["Login", "Register"])
        with tab[0]:
            login()
        with tab[1]:
            register()
    else:
        st.sidebar.button("Logout", on_click=lambda: st.session_state.update(token=None))
        st.sidebar.markdown("**User logged in**")

        history = fetch_history()
        st.subheader("Conversation History:")
        for item in history:
            st.markdown(f"**You:** {item['query']}")
            st.markdown(f"**Bot:** {item['response']}")
            st.markdown("---")

        # Chat input
        user_input = st.chat_input("Ask me anything...")
        if user_input:
            with st.spinner("Waiting for response..."):
                bot_response = send_message(user_input)
            if bot_response:
                st.markdown(f"**You:** {user_input}")
                st.markdown(f"**Bot:** {bot_response}")

if __name__ == "__main__":
    main()
