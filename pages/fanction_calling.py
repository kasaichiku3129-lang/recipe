import streamlit as st
from openai import OpenAI
import json

client = OpenAI()


# ダミー関数
def get_current_weather(location, unit="fahrenheit"):
    weather_info = {
        "location": location,
        "temperature": "72",
        "unit": unit,
        "forecast": ["sunny", "windy"],
    }
    return json.dumps(weather_info)


def run_conversation(user_input):
    # Step1
    response = client.responses.create(
        model="gpt-4o-mini",
        input=user_input,
        tools=[
            {
                "type": "function",
                "name": "get_current_weather",
                "description": "Get the current weather",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {"type": "string"},
                        "unit": {
                            "type": "string",
                            "enum": ["celsius", "fahrenheit"],
                        },
                    },
                    "required": ["location"],
                },
            }
        ],
    )

    st.write("first response")
    st.write(response)

    # Step2: tool呼び出しチェック
    tool_calls = response.output
    for item in tool_calls:
        if item.type == "function_call":
            function_name = item.name
            arguments = json.loads(item.arguments)

            # Step3: Python関数実行
            function_response = get_current_weather(
                location=arguments.get("location"),
                unit=arguments.get("unit"),
            )

            st.write("python function output")
            st.write(function_response)

            # Step4: 再度GPTへ
            second_response = client.responses.create(
                model="gpt-4o-mini",
                input=[
                    {
                        "role": "user",
                        "content": user_input,
                    },
                    {
                        "type": "function_call",
                        "call_id": item.call_id,
                        "name": function_name,
                        "arguments": item.arguments,
                    },
                    {
                        "type": "function_call_output",
                        "call_id": item.call_id,
                        "output": function_response,
                    },
                ],
            )

    return second_response.output_text


st.title("function calling")
user_input = st.text_input("どこの天気？")

if st.button("Run Conversation") and user_input:
    result = run_conversation(user_input)
    st.write("final answer")
    st.write(result)
