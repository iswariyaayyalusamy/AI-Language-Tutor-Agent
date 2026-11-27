import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Configured for OpenRouter
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENAI_API_KEY")
)

def get_ai_response(system_prompt: str, user_input: str) -> str:
    """Sends prompt and user input via OpenRouter API."""
    try:
        response = client.chat.completions.create(
            model="openai/gpt-4o-mini",  # OpenRouter model path
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ],
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"⚠️ API Error: {str(e)}. Please check your API key in `.env`."

#  import os
# from openai import OpenAI
# from dotenv import load_dotenv

# load_dotenv()
# client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# def get_ai_response(system_prompt: str, user_input: str) -> str:
#     """Sends prompt and user input to OpenAI API."""
#     try:
#         response = client.chat.completions.create(
#             model="gpt-4o-mini",
#             messages=[
#                 {"role": "system", "content": system_prompt},
#                 {"role": "user", "content": user_input}
#             ],
#             temperature=0.7
#         )
#         return response.choices[0].message.content
#     except Exception as e:
#         return f"⚠️ API Error: {str(e)}. Please check your OpenAI API key in `.env`."