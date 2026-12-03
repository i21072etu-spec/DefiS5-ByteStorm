"""Owner: Person B (see docs/roles/ROLE-backend.md, task 2).

Detection rule: docs/CURL-CHALLENGE.md "Detection rule we use".
A request gets the terminal version when any of these is true:
- ?format=text (forced; ?format=html forces the browser version),
- the User-Agent contains a known command-line client,
- the Accept header does not contain text/html.
"""

TERMINAL_AGENTS = ("curl", "wget", "httpie", "powershell", "python-requests", "xh", "libwww")


def is_terminal(request) -> bool:
    fmt = request.GET.get("format")
    if fmt in ("text", "html"):
        return fmt == "text"
    ua = request.headers.get("User-Agent", "").lower()
    if any(agent in ua for agent in TERMINAL_AGENTS):
        return True
    return "text/html" not in request.headers.get("Accept", "")


def wants_color(request) -> bool:
    return not ("T" in request.GET or "nocolor" in request.GET)
