import streamlit as st
from openai import OpenAI

client = OpenAI()

st.title("simple chat")

user_message = st.text_input(label="どうしましたか？")

if user_message:
    response = client.responses.create(model="gpt-4o-mini", input=user_message)
    st.write(response.output[0].content[0].text)
