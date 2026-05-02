import os
import re
from pathlib import Path

from google import genai
from google.genai import types
from dotenv import load_dotenv

from agent.prompts import build_system_prompt

load_dotenv()

DATA_PATH = Path(__file__).parent.parent / "data" / "products.json"
DEFAULT_MODEL = "gemini-2.0-flash"


class ComparadorAgent:
    def __init__(self, model_name: str = DEFAULT_MODEL):
        client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
        system_prompt = build_system_prompt(DATA_PATH)
        self.chat = client.chats.create(
            model=model_name,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
            ),
        )

    def send(self, user_input: str) -> dict:
        response = self.chat.send_message(user_input)
        text = response.text
        reasoning, clean = _extract_reasoning(text)
        return {
            "response": clean,
            "reasoning": reasoning,
        }

    def reset(self):
        self.chat._curated_history.clear()
        self.chat._comprehensive_history.clear()


def _extract_reasoning(text: str) -> tuple[str | None, str]:
    match = re.search(r"<RAZONAMIENTO>(.*?)</RAZONAMIENTO>", text, re.DOTALL)
    if not match:
        return None, text
    reasoning = match.group(1).strip()
    clean = text.replace(match.group(0), "").strip()
    return reasoning, clean
