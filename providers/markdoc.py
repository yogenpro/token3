"""Read Markdoc and Markdown-embedded HTML tables as inert text, without executing tags.

The original response remains the source payload/hash. This view only restores
explicit headings and table cells for the existing document readers.
"""
from html.parser import HTMLParser
import re

HTML_TIER_HEADINGS = frozenset(("Standard", "Batch", "Flex", "Priority"))


class _StrictHTMLTable(HTMLParser):
    """Parse one flat HTML table block, failing closed on nested or merged cells."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.rows = []
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "table":
            self.depth += 1
            if self.depth > 1:
                raise ValueError("Nested HTML table in Markdown document")
        elif tag == "tr":
            if self.row is not None:
                raise ValueError("Nested HTML table row in Markdown document")
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            if self.cell is not None:
                raise ValueError("Nested HTML table cell in Markdown document")
            if "colspan" in attrs or "rowspan" in attrs:
                raise ValueError("Merged HTML table cells require review")
            self.cell = []
        elif tag == "br" and self.cell is not None:
            self.cell.append(" ")

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None
        elif tag == "table":
            if self.depth == 0:
                raise ValueError("Unmatched HTML table end in Markdown document")
            self.depth -= 1


def _html_table_markdown(body):
    lines = body.splitlines()
    output, block, in_table = [], [], False
    for index, raw in enumerate(lines):
        line = raw.strip()
        if line == "<table>":
            if in_table:
                raise ValueError("Nested HTML table in Markdown document")
            in_table, block = True, [raw]
        elif line == "</table>":
            if not in_table:
                raise ValueError("Unmatched HTML table end in Markdown document")
            block.append(raw)
            parser = _StrictHTMLTable()
            parser.feed("\n".join(block))
            parser.close()
            if parser.depth != 0 or parser.row is not None or parser.cell is not None:
                raise ValueError("Malformed HTML table in Markdown document")
            groups = parser.rows
            if not groups or not groups[0] or any(len(r) != len(groups[0]) for r in groups):
                raise ValueError("Incomplete HTML table in Markdown document")
            for row_index, values in enumerate(groups):
                if any("|" in value for value in values):
                    raise ValueError("Unsupported pipe in HTML table cell")
                output.append("| " + " | ".join(values) + " |")
                if row_index == 0:
                    output.append("| " + " | ".join("---" for _ in values) + " |")
            in_table, block = False, []
        elif in_table:
            if "<table" in line.lower():
                raise ValueError("Nested HTML table in Markdown document")
            block.append(raw)
        elif line.startswith("## "):
            output.append(re.sub(r"\s*\{#[^}]+\}\s*$", "", line))
        elif line in HTML_TIER_HEADINGS:
            next_nonblank = next((lines[j].strip() for j in range(index + 1, len(lines)) if lines[j].strip()), "")
            output.append("### " + line if next_nonblank == "<table>" else raw)
        else:
            output.append(raw)
    if in_table:
        raise ValueError("Unclosed HTML table in Markdown document")
    return "\n".join(output)


def is_markdown_with_html_tables(body):
    stripped = body.lstrip()
    return (
        "<table>" in body
        and not stripped.lower().startswith(("<!doctype html", "<html"))
        and bool(re.search(r"^#{1,2} ", body, re.M))
    )


def table_markdown(body):
    if "{% table %}" not in body:
        if is_markdown_with_html_tables(body):
            return _html_table_markdown(body)
        return body
    output, cells, groups, in_table = [], [], [], False

    def row():
        nonlocal cells
        if cells:
            groups.append(cells)
            cells = []

    for raw in body.splitlines():
        line = raw.strip()
        if line == "{% table %}":
            if in_table:
                raise ValueError("Nested Markdoc table")
            in_table, cells, groups = True, [], []
        elif line == "{% /table %}":
            if not in_table:
                raise ValueError("Unmatched Markdoc table end")
            row()
            if not groups or not groups[0] or any(len(r) != len(groups[0]) for r in groups):
                raise ValueError("Incomplete Markdoc table")
            for index, values in enumerate(groups):
                if any("|" in value for value in values):
                    raise ValueError("Unsupported Markdoc pipe in table cell")
                output.append("| " + " | ".join(values) + " |")
                if index == 0:
                    output.append("| " + " | ".join("---" for _ in values) + " |")
            in_table = False
        elif in_table:
            if line == "---":
                row()
            elif line == "*" or line.startswith("* "):
                cells.append(line[2:])
            elif line and cells:
                cells[-1] += " " + line
            elif line:
                raise ValueError("Unrecognized Markdoc table cell")
        else:
            tab = re.fullmatch(r'{% tab title="([^"]+)" %}', line)
            if tab:
                output.append("### " + tab[1])
            elif line.startswith("## "):
                output.append(re.sub(r"\s*{% id=\"[^\"]+\" %}\s*$", "", line))
            else:
                output.append(raw)
    if in_table:
        raise ValueError("Unclosed Markdoc table")
    return "\n".join(output)
