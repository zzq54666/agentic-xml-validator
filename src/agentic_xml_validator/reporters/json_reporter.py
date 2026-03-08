"""JSON reporter."""

from __future__ import annotations

import json

from ..interfaces import IReporter
from ..models import ValidationReport


class JsonReporter(IReporter):
    def render(self, report: ValidationReport) -> str:
        return json.dumps(report.to_dict(), indent=2, sort_keys=True)
