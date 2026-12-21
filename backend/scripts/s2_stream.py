import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()

stream = client.models.generate_content_stream(
    model=os.environ["CHAT_MODEL"],
    contents="Write a short, friendly welcome message for a product knowledge tool.",
)

for chunk in stream:
    print(chunk.text or "", end="", flush=True)
print()