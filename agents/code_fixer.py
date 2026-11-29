from .bug_finder import _request
from .prompts import CODE_FIXER_PROMPT


class CodeFixer:
    name = "Code Fixer"

    def run(self, assistant, code: str, language: str, findings: str, context: str = "") -> str:
        request = _request(code, language, context)
        request += f"\n\nFindings to address:\n{findings}"
        return assistant.complete(CODE_FIXER_PROMPT, request, temperature=0.1)
