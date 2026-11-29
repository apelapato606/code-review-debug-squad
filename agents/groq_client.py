"""Groq API wrapper shared by all agents."""
from groq import Groq


class GroqAssistant:
    def __init__(self, api_key: str, model: str = "openai/gpt-oss-120b"):
        if not api_key or not api_key.strip():
            raise ValueError("A Groq API key is required. Add GROQ_API_KEY to .env or enter one in the sidebar.")
        self.client = Groq(api_key=api_key.strip())
        self.model = model.strip() or "openai/gpt-oss-120b"

    def complete(self, system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = response.choices[0].message.content
        return content or "The model returned an empty response."
