import google.generativeai as genai
import os
import json
import re
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.0-flash")


def extract_json_array(text: str):
    """
    Extract the first valid JSON array from LLM output.
    Handles:
    - Markdown fences
    - Leading/trailing explanations
    - Extra text before/after array
    """

    # Remove markdown code fences if present
    text = re.sub(r"```.*?```", lambda m: m.group(0).strip("`"), text, flags=re.DOTALL)

    # Find first '[' and last ']'
    start = text.find("[")
    end = text.rfind("]")

    if start == -1 or end == -1:
        return []

    candidate = text[start:end + 1]

    try:
        parsed = json.loads(candidate)

        if isinstance(parsed, list) and all(isinstance(x, str) for x in parsed):
            return parsed

    except json.JSONDecodeError:
        pass

    return []


def get_improvement_commands(context: str):
    prompt = f"""
You are an AI software engineer.

Return ONLY a valid JSON array of strings.
No markdown.
No explanations.
No backticks.
No code blocks.
Only pure JSON.

Each string must be a shell command.

Project context:
{context}

If no improvement possible return [].
"""

    response = model.generate_content(prompt)

    raw_text = response.text.strip()

    print(f"\n[MODEL RAW OUTPUT]\n{raw_text}\n")

    commands = extract_json_array(raw_text)

    print(f"[PARSED COMMANDS]\n{commands}\n")

    return commands
