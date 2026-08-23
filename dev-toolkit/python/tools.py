"""Developer utility library for the dev-toolkit collection.

Provides standalone, dependency-free helpers for common engineering tasks:
JSON to YAML-ish serialization, Base64 helpers, cryptographic hashes,
timestamp conversion, and UUID generation. Run the module directly to see
a demonstration of each utility.
"""

from __future__ import annotations

import base64
import hashlib
import json
import re
import time
import uuid
from datetime import datetime, timezone
from typing import Any


# ---------------------------------------------------------------------------
# JSON <-> YAML-ish conversion
# ---------------------------------------------------------------------------

def to_yaml(value: Any, indent: int = 0) -> str:
    """Serialize a JSON-compatible structure into a simple YAML-like string.

    Supports dicts, lists, strings, numbers, booleans, and None.
    """
    pad = "  " * indent
    out: list[str] = []
    if isinstance(value, dict):
        if not value:
            return pad + "{}\n"
        for key, item in value.items():
            if isinstance(item, (dict, list)):
                out.append(f"{pad}{key}:\n")
                out.append(to_yaml(item, indent + 1))
            else:
                out.append(f"{pad}{key}: {_scalar(item)}\n")
    elif isinstance(value, list):
        if not value:
            return pad + "[]\n"
        for item in value:
            if isinstance(item, (dict, list)):
                out.append(f"{pad}-\n")
                out.append(to_yaml(item, indent + 1))
            else:
                out.append(f"{pad}- {_scalar(item)}\n")
    else:
        out.append(f"{pad}{_scalar(value)}\n")
    return "".join(out)


def _scalar(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "null"
    if isinstance(value, str):
        if re.search(r"[:#{}\[\]\n]", value) or value == "":
            return json.dumps(value)
        return value
    return str(value)


def from_yaml(text: str) -> Any:
    """Parse the simple YAML-ish subset produced by to_yaml back to Python.

    Handles block mappings, block sequences of scalars, and inline scalars.
    """
    lines = [ln.rstrip() for ln in text.splitlines() if ln.strip() != ""]
    pos = 0

    def parse_block(current_indent: int) -> Any:
        nonlocal pos
        if pos >= len(lines):
            return None
        first = lines[pos]
        indent = len(first) - len(first.lstrip(" "))
        if first.lstrip().startswith("- "):
            return parse_sequence(indent)
        return parse_mapping(indent)

    def parse_mapping(indent: int) -> dict:
        nonlocal pos
        result: dict = {}
        while pos < len(lines):
            line = lines[pos]
            line_indent = len(line) - len(line.lstrip(" "))
            if line_indent < indent:
                break
            if line.lstrip().startswith("- "):
                break
            body = line.lstrip()
            key, _, rest = body.partition(":")
            key = key.strip()
            rest = rest.strip()
            pos += 1
            if rest == "":
                if pos < len(lines):
                    nxt = lines[pos]
                    nxt_indent = len(nxt) - len(nxt.lstrip(" "))
                    if nxt.lstrip().startswith("- ") and nxt_indent > line_indent:
                        result[key] = parse_sequence(nxt_indent)
                    elif nxt_indent > line_indent:
                        result[key] = parse_mapping(nxt_indent)
                    else:
                        result[key] = None
                else:
                    result[key] = None
            else:
                result[key] = _parse_scalar(rest)
        return result

    def parse_sequence(indent: int) -> list:
        nonlocal pos
        result: list = []
        while pos < len(lines):
            line = lines[pos]
            line_indent = len(line) - len(line.lstrip(" "))
            if line_indent < indent or not line.lstrip().startswith("- "):
                break
            rest = line.lstrip()[2:].strip()
            pos += 1
            if rest == "":
                if pos < len(lines):
                    nxt = lines[pos]
                    nxt_indent = len(nxt) - len(nxt.lstrip(" "))
                    if nxt.lstrip().startswith("- ") and nxt_indent > indent:
                        result.append(parse_sequence(nxt_indent))
                    elif nxt_indent > indent:
                        result.append(parse_mapping(nxt_indent))
                    else:
                        result.append(None)
                else:
                    result.append(None)
            else:
                result.append(_parse_scalar(rest))
        return result

    return parse_block(0)


def _parse_scalar(token: str) -> Any:
    if token == "null":
        return None
    if token == "true":
        return True
    if token == "false":
        return False
    try:
        if "." in token or "e" in token.lower():
            return float(token)
        return int(token)
    except ValueError:
        pass
    if (token.startswith('"') and token.endswith('"')) or (
        token.startswith("'") and token.endswith("'")
    ):
        return token[1:-1]
    return token


# ---------------------------------------------------------------------------
# Base64 helpers
# ---------------------------------------------------------------------------

def b64_encode(data: str, encoding: str = "utf-8") -> str:
    return base64.b64encode(data.encode(encoding)).decode("ascii")


def b64_decode(data: str, encoding: str = "utf-8") -> str:
    return base64.b64decode(data.encode("ascii")).decode(encoding)


# ---------------------------------------------------------------------------
# Hashes
# ---------------------------------------------------------------------------

def hash_string(data: str, algorithm: str = "sha256") -> str:
    h = hashlib.new(algorithm)
    h.update(data.encode("utf-8"))
    return h.hexdigest()


def hash_file(path: str, algorithm: str = "sha256") -> str:
    h = hashlib.new(algorithm)
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Timestamp conversion
# ---------------------------------------------------------------------------

def unix_to_iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()


def iso_to_unix(iso: str) -> float:
    return datetime.fromisoformat(iso).timestamp()


def now_unix() -> float:
    return time.time()


# ---------------------------------------------------------------------------
# UUID
# ---------------------------------------------------------------------------

def generate_uuid() -> str:
    return str(uuid.uuid4())


if __name__ == "__main__":
    sample = {
        "name": "dev-toolkit",
        "version": 1,
        "enabled": True,
        "tags": ["cli", "web", "utils"],
        "meta": {"author": "team", "public": False},
    }
    text = to_yaml(sample)
    print("YAML-ish:\n" + text)
    print("Round-trip equal:", from_yaml(text) == sample)

    encoded = b64_encode("hello world")
    print("b64:", encoded, "->", b64_decode(encoded))

    print("sha256:", hash_string("hello world"))
    print("iso:", unix_to_iso(now_unix()))
    print("uuid:", generate_uuid())
