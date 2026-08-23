"""A minimal Markdown to HTML converter with no external dependencies.

Supported syntax:
  - ATX headings: #, ##, ###, ####, #####, ######
  - Bold: **text**
  - Inline code: `code`
  - Links: [label](url)
  - Fenced code blocks: ``` ... ```
  - Unordered lists: - item
  - Paragraphs separated by blank lines
"""


def _escape_html(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def _inline(text: str) -> str:
    """Apply inline transformations to a line of text."""
    out = _escape_html(text)

    def replace_code(match):
        return "<code>%s</code>" % match.group(1)

    def replace_bold(match):
        return "<strong>%s</strong>" % match.group(1)

    def replace_link(match):
        return '<a href="%s">%s</a>' % (match.group(2), match.group(1))

    import re

    out = re.sub(r"`([^`]+)`", replace_code, out)
    out = re.sub(r"\*\*([^*]+)\*\*", replace_bold, out)
    out = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", replace_link, out)
    return out


def _render_block(lines: list[str]) -> str:
    html_parts: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]

        if line.strip().startswith("```"):
            i += 1
            code_lines: list[str] = []
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            code = _escape_html("\n".join(code_lines))
            html_parts.append("<pre><code>%s</code></pre>" % code)
            continue

        if line.startswith("#"):
            level = 0
            while level < len(line) and line[level] == "#":
                level += 1
            content = _inline(line[level:].strip())
            html_parts.append("<h%d>%s</h%d>" % (level, content, level))
            i += 1
            continue

        if line.lstrip().startswith("- "):
            items: list[str] = []
            while i < n and lines[i].lstrip().startswith("- "):
                items.append("<li>%s</li>" % _inline(lines[i].lstrip()[2:].strip()))
                i += 1
            html_parts.append("<ul>%s</ul>" % "".join(items))
            continue

        if line.strip() == "":
            i += 1
            continue

        paragraph: list[str] = []
        while i < n and lines[i].strip() != "" and not lines[i].startswith("#") \
                and not lines[i].lstrip().startswith("- ") \
                and not lines[i].strip().startswith("```"):
            paragraph.append(_inline(lines[i].strip()))
            i += 1
        html_parts.append("<p>%s</p>" % " ".join(paragraph))

    return "\n".join(html_parts)


def markdown_to_html(markdown: str) -> str:
    """Convert a Markdown string into an HTML fragment."""
    lines = markdown.replace("\r\n", "\n").split("\n")
    return _render_block(lines)
