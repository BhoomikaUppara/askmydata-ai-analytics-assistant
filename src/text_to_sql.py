import os
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.db import run_query
from src.schema import SCHEMA_DESCRIPTION
from src.validator import validate_sql

load_dotenv()

MODEL = "gemini-3.5-flash-lite"

SYSTEM_PROMPT = f"""You are a MySQL expert. Convert the user's question into one MySQL SELECT query.
Rules:
- Return only the SQL. No explanation, no markdown.
- Only SELECT (or WITH ... SELECT). Never modify data.
- Use only the tables and columns in the schema below.

{SCHEMA_DESCRIPTION}"""


def generate_sql(question):
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    response = client.models.generate_content(
        model=MODEL,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0,
        ),
    )
    text = response.text.strip()
    text = re.sub(r"^```(?:sql)?|```$", "", text, flags=re.MULTILINE).strip()
    return text


def ask(question):
    sql = generate_sql(question)
    safe_sql = validate_sql(sql)
    columns, rows = run_query(safe_sql)
    return safe_sql, columns, rows


if __name__ == "__main__":
    while True:
        q = input("\nQuestion (or 'quit'): ").strip()
        if q.lower() == "quit":
            break
        try:
            sql, columns, rows = ask(q)
            print("\nSQL:", sql)
            print(columns)
            for row in rows[:10]:
                print(row)
        except Exception as e:
            print("Error:", e)