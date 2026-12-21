import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel
from pydantic import ValidationError

load_dotenv()
client = genai.Client()


class Requirement(BaseModel):
    req_key: str
    text: str


class PRDExtraction(BaseModel):
    feature: str
    requirements: list[Requirement]


prd_text = open("../sampledata/prd-refunds.md", encoding="utf-8").read()

prompt = f"""Extract the feature name and every distinct requirement from this PRD.
A requirement is any statement of something the product must do or allow.
If a requirement has an ID (like REF-1), put it in req_key. If it has no ID, leave req_key null.
Do not invent, merge or skip requirements. Copy the requirement text as written.

PRD:
{prd_text}"""

response = client.models.generate_content(
    model=os.environ["CHAT_MODEL"],
    contents=prompt,
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=PRDExtraction,
        temperature=0.0,
    ),
)

result = PRDExtraction.model_validate_json(response.text)
if isinstance(result, ValidationError):
    print("Validation error:", result)


# for i, r in enumerate(result.requirements, start=1):
#     if not r.req_key:
#         r.req_key = f"REQ-{i}" 


print(response.text)
# print(result.feature)
# for r in result.requirements:
#     print(r.req_key, "->", r.text)

