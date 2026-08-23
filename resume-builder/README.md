# resume-builder

A small, dependency-light toolkit for building, previewing, and exporting
curriculum vitae and resumes. A resume is described once as a JSON document
and can be exported to PDF (via reportlab) or to a LaTeX source file, with a
TypeScript validator that the browser frontend shares for live validation.

## Repository layout

```
resume-builder/
  index.html              # existing frontend (not modified)
  css/                    # existing frontend styles
  js/                     # existing frontend scripts
  python/
    sample_resume.json    # example resume document
    parse.py              # load, validate, and flatten a resume JSON
    export.py             # render resume JSON to PDF and LaTeX
    requirements.txt      # python dependencies
  typescript/
    validator.ts          # validateResume(obj): string[] schema checker
  README.md
  LICENSE
```

## JSON schema

A resume document is a single JSON object with the following shape:

```json
{
  "basics": {
    "name": "string (required)",
    "label": "string (optional)",
    "email": "string (required)",
    "phone": "string (optional)",
    "url": "string (optional)",
    "summary": "string (optional)",
    "location": { "city": "string", "countryCode": "string" },
    "profiles": [ { "network": "string", "username": "string", "url": "string" } ]
  },
  "work": [
    {
      "company": "string (required)",
      "position": "string (required)",
      "startDate": "string (optional, YYYY-MM-DD)",
      "endDate": "string (optional, YYYY-MM-DD)",
      "summary": "string (optional)",
      "highlights": ["string", "..."]
    }
  ],
  "education": [
    {
      "institution": "string (required)",
      "area": "string (optional)",
      "studyType": "string (optional)",
      "startDate": "string (optional)",
      "endDate": "string (optional)"
    }
  ],
  "skills": [ { "name": "string (required)", "level": "string (optional)" } ]
}
```

## Python pipeline

### Parsing and validation

`parse.py` loads a resume JSON file, validates its structure, and emits a
flattened representation suitable for indexing or preview rendering.

```bash
python python/parse.py python/sample_resume.json
```

The `validate()` function returns a list of human-readable errors; an empty
list means the document is valid. `flatten()` produces a single-level mapping
such as `name`, `companies`, `skills`, and `location`.

### Exporting

`export.py` converts a resume JSON into two artifacts:

- A LaTeX source file (`<name>.tex`) produced by `to_latex()`, which escapes
  special characters and maps each section (summary, experience, education,
  skills) to a `\section*` block.
- A PDF file (`<name>.pdf`) produced by `to_pdf()` using reportlab's
  platypus layout engine.

```bash
pip install -r python/requirements.txt
python python/export.py python/sample_resume.json resume.pdf
```

The LaTeX output can be compiled with any standard toolchain:

```bash
pdflatex sample_resume.tex
```

## TypeScript validator

`typescript/validator.ts` exports `validateResume(obj: unknown): string[]`, a
pure function with no runtime dependencies. It checks required fields, value
types, and array element shapes, and returns an array of error messages
(empty when valid). The same rules are enforced by `parse.py` on the backend,
so the browser and the export pipeline stay consistent.

```ts
import { validateResume } from "./typescript/validator";

const errors = validateResume(jsonValue);
if (errors.length > 0) {
  console.error("Invalid resume:", errors);
}
```

This module is compatible with `tsc` and modern bundlers.

## License

Released under the MIT License. See LICENSE.
