from .bug_finder import _request
from .prompts import STYLE_REVIEWER_PROMPT


class StyleReviewer:
    name = "Style/Lint Reviewer"

    def run(self, assistant, code: str, language: str, context: str = "") -> str:
        return assistant.complete(STYLE_REVIEWER_PROMPT, _request(code, language, context))
