"""Owner: Person B (docs/roles/ROLE-backend.md, task 3).

- terminal_route: decorator used by every terminal view (CONTRACT section 5).
- spa_index: React index.html for browsers.
- home (/), help_view (/aide), anim (/anim), not_found (catch-all).
"""


def terminal_route(view):
    raise NotImplementedError("Person B, task 3")


urlpatterns = [
    # TODO(Person B, task 3): re_path(r"^$", home), re_path(r"^aide/?$", help_view),
    # re_path(r"^anim/?$", anim)
]
