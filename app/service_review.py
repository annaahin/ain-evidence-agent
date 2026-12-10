"""Verify one extracted field against evidence for the specified service."""
import json
import re
from pathlib import Path

from . import photo_specs as specs



def policy(service):
    for path in (Path(__file__).resolve().parents[1] / "data/service-policies").glob("*.json"):
        doc = json.loads(path.read_text())
        if service == doc["service"]:
            return doc["title"], doc["quote"], doc.get("source")
    return None


def verify(service, field, value, quote):
    record = {}
    evidence = policy(service)
    if evidence is None:
        return dict(record, status="review", reason="NO_SERVICE_EVIDENCE")
    title, citation, url = evidence
    record.update(document=title, evidence=citation, source=url)
    pattern = {"count": specs.COUNT, "size": specs.SIZE}.get(field)
    if pattern is None:
        return dict(record, status="review", reason="UNKNOWN_FIELD")
    stated = list(pattern.finditer(specs.normalized(quote)))
    cited = list(pattern.finditer(specs.normalized(citation)))
    if len(stated) != 1 or len(cited) != 1 or re.search(r"않|아니라|아닌|아닙|[?？]|이상|이하|이내|미만|최소|최대|또는", quote):
        return dict(record, status="review", reason="AMBIGUOUS_CLAIM")
    observed, expected = specs.value(stated[0]), specs.value(cited[0])
    if observed is None or expected is None:
        return dict(record, status="review", reason="UNKNOWN_UNIT")
    canonical = str(observed) if field == "count" else "x".join(format(x.normalize(), "f") for x in observed)
    if canonical != value.strip().lower().replace("×", "x").replace(" ", ""):
        return dict(record, status="review", reason="EXTRACTION_MISMATCH")
    return dict(record, status="supported" if observed == expected else "contradicted")
