import os
import streamlit as st
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Get Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

# Page configuration
st.set_page_config(
    page_title="AI Chatbot",
    page_icon="🤖",
    layout="centered"
)

# Title
st.title("🤖 AI Chatbot")
st.caption("Powered by Google Gemini")

# Check API key
if not api_key:
    st.error("Gemini API key was not found. Please check your .env file.")
    st.stop()

# Store conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
user_message = st.chat_input("Type your message here...")

if user_message:

    # Display user message
    with st.chat_message("user"):
        st.markdown(user_message)

    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_message
    })

    try:
        # Create a fresh Gemini client for this request
        client = genai.Client(api_key=api_key)

        # Build conversation history
        conversation = []

        for message in st.session_state.messages:
            role = "User" if message["role"] == "user" else "Assistant"
            conversation.append(
                f"{role}: {message['content']}"
            )

        conversation_text = "\n\n".join(conversation)

        # Send conversation to Gemini
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"""
You are a helpful AI chatbot.

Use the previous conversation to understand follow-up questions.

If the user says words such as:
- it
- its
- they
- them
- this
- that

use the previous conversation to understand what they are referring to.

Give clear, accurate and useful answers.

Previous conversation:

{conversation_text}

Now provide the best answer to the user's latest question.
"""
        )

        # Get response text
        answer = response.text

        # Display chatbot response
        with st.chat_message("assistant"):
            st.markdown(answer)

        # Save chatbot response
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    except Exception as e:
        st.error(f"Something went wrong: {e}")