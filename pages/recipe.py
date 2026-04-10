import streamlit as st
import json
from openai import OpenAI
from pydantic import BaseModel, Field
import requests
import os
from PIL import Image
import io


# ----------------------
# 1. Pydanticモデル
# ----------------------
class Ingredient(BaseModel):
    ingredient: str = Field(description="材料名")
    quantity: str = Field(description="分量")


class Recipe(BaseModel):
    ingredients: list[Ingredient]
    instructions: list[str]
    in_english: str = Field(description="料理名の英語")


# ----------------------
# 2. Function Calling
# ----------------------
OUTPUT_RECIPE_FUNCTION = {
    "name": "output_recipe",
    "description": "レシピを出力する",
    "parameters": Recipe.schema(),
}

client = OpenAI()

PROMPT_TEMPLATE = """料理のレシピを考えてください。
料理名: {dish}
"""

# ----------------------
# 3. UI
# ----------------------
st.title("レシピ生成AI")

dish = st.text_input("料理名を入力してください（例：カレーライス）")

if dish:
    with st.spinner("AIがレシピを考えています..."):
        try:
            # ----------------------
            # レシピ生成
            # ----------------------
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "user", "content": PROMPT_TEMPLATE.format(dish=dish)}
                ],
                functions=[OUTPUT_RECIPE_FUNCTION],
                function_call={"name": "output_recipe"},
            )

            response_message = response.choices[0].message
            function_call_args = response_message.function_call.arguments

            recipe = json.loads(function_call_args)

            # ----------------------
            # 表示
            # ----------------------
            st.subheader(f"「{dish}」の作り方")

            st.markdown("### 材料")
            st.table(recipe["ingredients"])

            st.markdown("### 手順")
            for i, instruction in enumerate(recipe["instructions"]):
                st.write(f"{i+1}. {instruction}")

            # ----------------------
            # 画像生成（ここ重要！）
            # ----------------------
            st.markdown("### 完成イメージ")

            api_key = os.environ["STABILITY_KEY"]

            url = "https://api.stability.ai/v2beta/stable-image/generate/core"

            headers = {"Authorization": f"Bearer {api_key}", "Accept": "image/*"}

            img_response = requests.post(
                url,
                headers={"Authorization": f"Bearer {api_key}", "Accept": "image/*"},
                files={
                    "prompt": (
                        None,
                        recipe["in_english"] + ", realistic food photography",
                    ),
                    "width": (None, "512"),
                    "height": (None, "512"),
                    "output_format": (None, "png"),
                },
            )

            if img_response.status_code == 200:
                img = Image.open(io.BytesIO(img_response.content))
                st.image(img)
            else:
                st.warning("画像生成に失敗しました")

        except Exception as e:
            st.error(f"エラーが発生しました: {e}")
