import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()


config=types.GenerateContentConfig(
    system_instruction="You are a concise teacher. Use analogies from mobile app development.",
    temperature=0.0,
)


response = client.models.generate_content(
    model=os.environ["CHAT_MODEL"],
    contents="Explain what an embedding is in two sentences, for a React Native developer.",
    config=config
)
print(response.text)