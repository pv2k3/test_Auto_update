import google.generativeai as genai
import os

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-1.5-flash")


def get_improvement_commands(context: str):
    prompt = f"""
You are an AI software engineer.

You are improving a Python command runner project.

Rules:
- Return ONLY a valid Python list of strings.
- Each string must be a shell command.
- No explanations.
- No markdown.
- Only commands.

Project context:
{context}

Your job:
1. Improve UI.
2. Fix errors if any.
3. Update files.
4. Use git add and git commit after changes.
5. If no improvement possible return empty list [].
"""

    response = model.generate_content(prompt)
    text = response.text.strip()

    try:
        commands = eval(text)
        if isinstance(commands, list):
            return commands
    except:
        return []

    return []
