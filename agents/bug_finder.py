from .prompts import BUG_FINDER_PROMPT


class BugFinder:
    name = "Bug Finder"

    def run(self, assistant, code: str, language: str, context: str = "") -> str:
        return assistant.complete(BUG_FINDER_PROMPT, _request(code, language, context))


def _request(code: str, language: str, context: str) -> str:
    return f"Language: {language}\n\nRelevant retrieved project context:\n{context or '(none)'}\n\nCode to inspect:\n```{language}\n{code}\n```"
