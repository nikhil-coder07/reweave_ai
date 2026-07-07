import anthropic
import json
import re
from django.conf import settings


def get_client():
    """Returns a configured Anthropic client."""
    return anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def call_ai(prompt: str, system: str = None) -> str:
    """
    Call Claude and return the text response.
    Use this for plain text responses.
    """
    client = get_client()
    messages = [{"role": "user", "content": prompt}]

    kwargs = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 1024,
        "messages": messages,
    }
    if system:
        kwargs["system"] = system

    response = client.messages.create(**kwargs)
    return response.content[0].text


def call_ai_json(prompt: str, system: str = None) -> dict:
    """
    Call Claude and return a parsed JSON dict.
    Use this for structured AI responses.
    """
    text = call_ai(prompt, system)
    # Strip markdown code fences if present
    clean = re.sub(r'```json|```', '', text).strip()
    return json.loads(clean)