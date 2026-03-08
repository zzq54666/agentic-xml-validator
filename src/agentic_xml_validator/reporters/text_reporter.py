"""Human-readable text reporter."""

from __future__ import annotations

from ..interfaces import IReporter
from ..models import ValidationReport


class TextReporter(IReporter):
    def render(self, report: ValidationReport) -> str:
        lines = [
            f"valid: {str(report.is_valid).lower()}",
            f"issues: {len(report.issues)}",
        ]
        for index, issue in enumerate(report.issues, start=1):
            location = []
            if issue.location.line is not None:
                location.append(f"line={issue.location.line}")
            if issue.location.column is not None:
                location.append(f"col={issue.location.column}")
            location_text = f" ({', '.join(location)})" if location else ""
            lines.append(f"{index}. [{issue.code}] {issue.message}{location_text}")
            if issue.fix_hint:
                lines.append(f"   fix: {issue.fix_hint}")
        return "\n".join(lines)
