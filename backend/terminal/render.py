"""Owner: Person C (docs/roles/ROLE-front-flair.md, task 1). Used by every screen.

Pure helpers for 80-column ANSI text. No Django imports.
Signatures: docs/CONTRACT.md section 6.
"""

import re
import textwrap

WIDTH = 80
RESET = "\x1b[0m"
ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")

SGR = {
    "bold": 1, "dim": 2, "italic": 3, "underline": 4,
    "red": 31, "green": 32, "yellow": 33, "blue": 34,
    "magenta": 35, "cyan": 36, "white": 37, "gray": 90,
}

BADGES = {
    "ok": ("[ OK ]", "green"),
    "warning": ("[ATTENTION]", "yellow"),
    "fatigue": ("[ATTENTION]", "yellow"),
    "danger": ("[DANGER]", "red"),
    "inconnu": ("[ ? ]", "gray"),
}


def paint(text: str, *styles: str, color: bool = True) -> str:
    if not color or not styles:
        return text
    codes = ";".join(str(SGR[s]) for s in styles)
    return f"\x1b[{codes}m{text}{RESET}"


def strip_ansi(s: str) -> str:
    return ANSI_RE.sub("", s)


def visible_len(s: str) -> int:
    return len(strip_ansi(s))


def _truncate(s: str, width: int, ellipsis: str = "") -> str:
    """Cut `s` to `width` visible chars, keeping escape codes intact."""
    if visible_len(s) <= width:
        return s
    keep = max(width - len(ellipsis), 0)
    out, seen, pos = [], 0, 0
    for m in ANSI_RE.finditer(s):
        chunk = s[pos:m.start()]
        if seen + len(chunk) >= keep:
            out.append(chunk[:keep - seen])
            seen = keep
            break
        out.append(chunk)
        seen += len(chunk)
        out.append(m.group())
        pos = m.end()
    else:
        out.append(s[pos:pos + keep - seen])
    text = "".join(out) + ellipsis
    return text + RESET if "\x1b" in text else text


def pad(s: str, width: int, align: str = "left") -> str:
    gap = width - visible_len(s)
    if gap <= 0:
        return s
    if align == "right":
        return " " * gap + s
    if align == "center":
        left = gap // 2
        return " " * left + s + " " * (gap - left)
    return s + " " * gap


def wrap(text: str, width: int = WIDTH) -> list[str]:
    lines = []
    for paragraph in text.split("\n"):
        lines += textwrap.wrap(paragraph, width) or [""]
    return lines


def box(title: str, lines: list[str], *, color: bool, style: str = "cyan",
        width: int = WIDTH) -> list[str]:
    inner = width - 4
    if title:
        title = _truncate(title, width - 6, "…")
        top = (paint("┌─ ", style, color=color) + paint(title, "bold", color=color)
               + paint(" " + "─" * (width - 5 - visible_len(title)) + "┐", style, color=color))
    else:
        top = paint("┌" + "─" * (width - 2) + "┐", style, color=color)
    side = paint("│", style, color=color)
    out = [top]
    for line in lines:
        out.append(f"{side} {pad(_truncate(line, inner, '…'), inner)} {side}")
    out.append(paint("└" + "─" * (width - 2) + "┘", style, color=color))
    return out


def table(headers: list[str], rows: list[list[str]], *, color: bool,
          widths: list[int] | None = None) -> list[str]:
    sep = "  "
    if widths is None:
        widths = [max(visible_len(str(c)) for c in col) for col in zip(headers, *rows)]
    widths = list(widths)
    budget = WIDTH - len(sep) * (len(widths) - 1)
    while sum(widths) > budget and max(widths) > 1:
        widths[widths.index(max(widths))] -= 1

    def fmt(cells):
        return sep.join(pad(_truncate(str(c), w, "…"), w) for c, w in zip(cells, widths)).rstrip()

    total = sum(widths) + len(sep) * (len(widths) - 1)
    out = [paint(fmt(headers), "bold", color=color), paint("─" * total, "gray", color=color)]
    out += [fmt(row) for row in rows]
    return out


def bar(value: float, total: float, width: int = 30) -> str:
    filled = 0 if total <= 0 else round(width * max(0.0, min(value / total, 1.0)))
    return "█" * filled + "░" * (width - filled)


def status_badge(status: str, *, color: bool) -> str:
    text, style = BADGES.get(status, BADGES["inconnu"])
    return paint(text, style, "bold", color=color)


def footer(commands: list[tuple[str, str]], *, color: bool, base: str) -> list[str]:
    out = [paint("─" * WIDTH, "gray", color=color)]
    for path, label in commands:
        cmd = f"curl -sL {base}{path}"
        if 2 + len(cmd) + 3 + len(label) <= WIDTH:
            out.append("  " + paint(cmd, "cyan", color=color)
                       + paint(pad(label, WIDTH - 2 - len(cmd), "right"), "gray", color=color))
        else:
            out.append("  " + paint(cmd, "cyan", color=color))
            out.append("      " + paint(label, "gray", color=color))
    return out


TRAILING_RE = re.compile(r" +((?:\x1b\[[0-9;?]*[A-Za-z])*)$")


def _rstrip(line: str) -> str:
    """Drop trailing spaces, including spaces hidden before trailing escape codes."""
    while True:
        new = TRAILING_RE.sub(r"\1", line)
        if new == line:
            return line
        line = new


def header(title: str, right: str = "", *, color: bool) -> list[str]:
    """Screen header: 'NAMIB · TITLE' left, `right` (gray) right-aligned, then a blank line.
    `right` is dropped when it does not fit in 80 columns (never wraps)."""
    left = f"NAMIB · {title}"
    if len(left) > WIDTH:
        left = _truncate(left, WIDTH, "…")
    line = paint(left, "bold", "cyan", color=color)
    gap = WIDTH - len(left) - len(right)
    if right and gap >= 2:
        line += " " * gap + paint(right, "gray", color=color)
    return [line, ""]


def plural(n: int, one: str, many: str) -> str:
    """French plural: 0 and 1 take the singular. plural(2, 'alerte', 'alertes') -> '2 alertes'."""
    return f"{n} {one if abs(n) <= 1 else many}"


def verdict(text: str, style: str, *, color: bool) -> list[str]:
    """Big 3-line framed verdict shown first on POST results, e.g. '✔  TÂCHE VALIDÉE'."""
    inner = f"   {text}   "
    edge = "█" * (len(inner) + 4)
    return [paint(edge, style, color=color),
            paint("██", style, color=color) + paint(inner, style, "bold", color=color)
            + paint("██", style, color=color),
            paint(edge, style, color=color)]


# Windows-safe mode (?ascii): every mapping keeps the width (1 char), except "→".
ASCII_MAP = {
    **dict.fromkeys("┌┐└┘├┤┬┴┼", "+"), "─": "-", "│": "|",
    "█": "#", "▓": "=", "▒": "=", "░": ".",
    **dict.fromkeys("▁▂▃▄", "_"), **dict.fromkeys("▅▆▇", "="),
    "✔": "v", "✘": "x", "●": "*", "○": "o", "▲": "^", "▼": "v", "↑": "^", "↺": "o",
    "•": "*", "·": ".", "≈": "~", "…": ".", "°": "o", "—": "-", "–": "-",
    "\u2019": "'", "«": '"', "»": '"', "\u00a0": " ",
}
LATIN_EXTRA = "œŒ"


def _ascii_char(ch: str) -> str:
    if ch < "\x80":
        return ch
    if ch in ASCII_MAP:
        return ASCII_MAP[ch]
    if (ch.isalpha() and ord(ch) <= 0xFF) or ch in LATIN_EXTRA:
        return ch  # accented letters stay (é è à ç ...)
    return "?"


def to_ascii(text: str) -> str:
    """Windows-safe text: box drawing, blocks and symbols become ASCII, accents stay.
    Escape codes are ASCII so they pass through unchanged. Lines keep their width,
    except "→" which becomes "->" when the line still fits 80 columns (else ">")."""
    out = []
    for line in text.split("\n"):
        line = "".join(ch if ch == "→" else _ascii_char(ch) for ch in line)
        if "→" in line:
            wide = line.replace("→", "->")
            line = wide if visible_len(wide) <= WIDTH else line.replace("→", ">")
        out.append(line)
    return "\n".join(out)


def fit80(lines: list[str]) -> str:
    rows = "\n".join(lines).split("\n")
    text = "\n".join(_rstrip(_truncate(line, WIDTH)) for line in rows)
    if "\x1b" in text:
        text += RESET
    return text + "\n"
