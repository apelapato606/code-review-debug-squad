from .bug_finder import _request
from .prompts import TEST_WRITER_PROMPT


class TestWriter:
    name = "Test Writer"

    def run(self, assistant, code: str, language: str, findings: str, context: str = "") -> str:
        request = _request(code, language, context)
        request += f"\n\nReview findings and changes to cover:\n{findings}"
        return assistant.complete(TEST_WRITER_PROMPT, request, temperature=0.2)
