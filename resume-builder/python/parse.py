import json
import sys
from typing import Any, Dict, List, Tuple


class ResumeError(Exception):
    """Raised when a resume document fails validation."""


def _require(obj: Any, path: str, errors: List[str]) -> bool:
    if obj is None:
        errors.append("Missing required field: %s" % path)
        return False
    return True


def flatten(resume: Dict[str, Any]) -> Dict[str, Any]:
    """Flatten a parsed resume into a single-level mapping of label -> value.

    The flattened form is useful for search indexing and for simple preview
    rendering in the browser frontend.
    """
    out: Dict[str, Any] = {}

    basics = resume.get("basics", {})
    if isinstance(basics, dict):
        out["name"] = basics.get("name", "")
        out["label"] = basics.get("label", "")
        out["email"] = basics.get("email", "")
        out["phone"] = basics.get("phone", "")
        out["summary"] = basics.get("summary", "")
        location = basics.get("location", {})
        if isinstance(location, dict):
            out["location"] = "{city}, {countryCode}".format(
                city=location.get("city", ""),
                countryCode=location.get("countryCode", ""),
            )

    work = resume.get("work", [])
    out["companies"] = [
        w.get("company", "") for w in work if isinstance(w, dict)
    ]
    out["role_count"] = len([w for w in work if isinstance(w, dict)])

    education = resume.get("education", [])
    out["schools"] = [
        e.get("institution", "") for e in education if isinstance(e, dict)
    ]

    skills = resume.get("skills", [])
    out["skills"] = [
        s.get("name", "") for s in skills if isinstance(s, dict)
    ]

    return out


def parse(path: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Load a resume JSON file, validate it, and return (resume, flat)."""
    with open(path, "r", encoding="utf-8") as handle:
        raw = json.load(handle)

    errors = validate(raw)
    if errors:
        raise ResumeError("Invalid resume: " + "; ".join(errors))

    return raw, flatten(raw)


def validate(resume: Any) -> List[str]:
    """Return a list of human-readable schema errors (empty if valid)."""
    errors: List[str] = []
    if not isinstance(resume, dict):
        return ["Root document must be a JSON object."]

    basics = resume.get("basics")
    if not isinstance(basics, dict):
        errors.append("Field 'basics' must be an object.")
    else:
        for field in ("name", "email"):
            if not isinstance(basics.get(field), str) or not basics.get(field):
                errors.append("basics.%s must be a non-empty string." % field)

    work = resume.get("work", [])
    if work is not None and not isinstance(work, list):
        errors.append("Field 'work' must be a list when present.")
    elif isinstance(work, list):
        for i, item in enumerate(work):
            if not isinstance(item, dict):
                errors.append("work[%d] must be an object." % i)
                continue
            if not isinstance(item.get("company"), str) or not item.get("company"):
                errors.append("work[%d].company must be a non-empty string." % i)
            if not isinstance(item.get("position"), str) or not item.get("position"):
                errors.append("work[%d].position must be a non-empty string." % i)

    education = resume.get("education", [])
    if education is not None and not isinstance(education, list):
        errors.append("Field 'education' must be a list when present.")

    skills = resume.get("skills", [])
    if skills is not None and not isinstance(skills, list):
        errors.append("Field 'skills' must be a list when present.")
    elif isinstance(skills, list):
        for i, item in enumerate(skills):
            if not isinstance(item, dict) or not isinstance(item.get("name"), str):
                errors.append("skills[%d].name must be a string." % i)

    return errors


def main(argv: List[str]) -> int:
    if len(argv) != 2:
        print("usage: parse.py <resume.json>", file=sys.stderr)
        return 2
    try:
        resume, flat = parse(argv[1])
    except (ResumeError, json.JSONDecodeError, OSError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    print(json.dumps(flat, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
