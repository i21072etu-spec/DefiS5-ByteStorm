"""Owner: Person B (see docs/roles/ROLE-backend.md, task 2).

Detection rule: docs/CURL-CHALLENGE.md "Detection rule we use".
"""

TERMINAL_AGENTS = ("curl", "wget", "httpie", "powershell", "python-requests", "xh", "libwww")


def is_terminal(request) -> bool:
    raise NotImplementedError("Person B, task 2")


def wants_color(request) -> bool:
    raise NotImplementedError("Person B, task 2")
