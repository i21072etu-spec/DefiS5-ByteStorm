"""Owner: Person B (see docs/roles/ROLE-backend.md, task 2).

Sets request.is_terminal / request.term_color, adds Vary: User-Agent, Accept.
"""

from django.utils.cache import patch_vary_headers

from terminal.detect import is_terminal, wants_color


class TerminalMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.is_terminal = is_terminal(request)
        request.term_color = wants_color(request)
        response = self.get_response(request)
        patch_vary_headers(response, ("User-Agent", "Accept"))
        return response
