"""Owner: Person B (see docs/roles/ROLE-backend.md, task 2).

Sets request.is_terminal / request.term_color, adds Vary: User-Agent, Accept.
"""


class TerminalMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # TODO(Person B, task 2): use detect.is_terminal / detect.wants_color
        # and patch_vary_headers(response, ("User-Agent", "Accept")).
        request.is_terminal = False
        request.term_color = True
        return self.get_response(request)
