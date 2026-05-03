import os
import re

from google import genai
from google.genai import types
from dotenv import load_dotenv

from agent.prompts import SYSTEM_PROMPT
from agent.tools import search_products, get_product_details, calculate_monthly_cost
from agent.tool_declarations import TOOL_DECLARATIONS

load_dotenv()

DEFAULT_MODEL = "gemini-2.5-flash"

_TOOL_FUNCTIONS = {
    "search_products": search_products,
    "get_product_details": get_product_details,
    "calculate_monthly_cost": calculate_monthly_cost,
}


class ComparadorAgent:
    def __init__(self, model_name: str = DEFAULT_MODEL):
        self._client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
        self.chat = self._client.chats.create(
            model=model_name,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                tools=[TOOL_DECLARATIONS],
            ),
        )

    def send(self, user_input: str) -> dict:
        response = self.chat.send_message(user_input)
        tool_calls_log: list[dict] = []

        while response.function_calls:
            parts = []
            for fc in response.function_calls:
                args = dict(fc.args) if fc.args else {}
                result = _TOOL_FUNCTIONS[fc.name](**args)
                tool_calls_log.append({"tool": fc.name, "args": args, "result": result})
                parts.append(
                    types.Part.from_function_response(
                        name=fc.name,
                        response={"result": result},
                    )
                )
            response = self.chat.send_message(parts)

        text = response.text or ""
        reasoning, clean = _extract_reasoning(text)
        return {
            "response": clean,
            "reasoning": reasoning,
            "tool_calls": tool_calls_log,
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
