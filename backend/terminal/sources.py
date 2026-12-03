"""Per-request data source for the terminal views.

Requests for the principal app's domain (settings.PRINCIPAL_HOSTS) read and write
through its public REST API (explorer.remote); every other host keeps our own DB
(explorer.services). Nothing is stored between requests.
"""

from types import SimpleNamespace

from django.conf import settings
from django.http.request import split_domain_port


def is_principal(request) -> bool:
    domain, _ = split_domain_port(request.get_host())
    hosts = {h.strip().lower() for h in getattr(settings, "PRINCIPAL_HOSTS", [])}
    return domain.lower() in hosts


def services_for(request) -> SimpleNamespace:
    """SimpleNamespace(cockpit=..., missions=..., vigilance=...) for this request."""
    if is_principal(request):
        from explorer.remote import cockpit, missions, vigilance
    else:
        from explorer.services import cockpit, missions, vigilance
    return SimpleNamespace(cockpit=cockpit, missions=missions, vigilance=vigilance)
