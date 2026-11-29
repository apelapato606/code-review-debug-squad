"""Coordinate the four specialist agents."""
from .bug_finder import BugFinder
from .style_reviewer import StyleReviewer
from .code_fixer import CodeFixer
from .test_writer import TestWriter


class ReviewSquad:
    def __init__(self, assistant):
        self.assistant = assistant

    def review(self, code: str, language: str, context: str = "", run_fix: bool = True, run_tests: bool = True) -> dict[str, str]:
        results = {
            "bugs": BugFinder().run(self.assistant, code, language, context),
            "style": StyleReviewer().run(self.assistant, code, language, context),
        }
        findings = f"Bug Finder:\n{results['bugs']}\n\nStyle/Lint Reviewer:\n{results['style']}"
        if run_fix:
            results["fix"] = CodeFixer().run(self.assistant, code, language, findings, context)
        if run_tests:
            results["tests"] = TestWriter().run(self.assistant, code, language, findings, context)
        return results
