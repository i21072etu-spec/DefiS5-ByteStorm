"""Owner: Mohamed. Shared by all service modules (docs/CONTRACT.md section 3)."""

import copy
import json
from functools import cache

from django.conf import settings

SOURCES = ("web", "terminal")


class ServiceError(Exception):
    pass


class NotFound(ServiceError):
    pass


class Invalid(ServiceError):
    pass


class Unavailable(ServiceError):
    """A remote data source (the principal app's REST API) did not answer: HTTP 503."""


@cache
def _load(module, name):
    with open(settings.FIXTURES_DIR / module / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


def fixture(module, name):
    """Sample output from docs/fixtures/<module>/<name>.json (skeleton only)."""
    return copy.deepcopy(_load(module, name))
