"""Fake principal REST API for tests (no network): answers from docs/fixtures/principal/.

    fake = FakePrincipal()
    with mock.patch("explorer.remote.client.request", fake):
        ...
    fake.calls -> [(method, path, body, params), ...]
"""

import copy
import json
import re
from functools import cache

from django.conf import settings

from explorer.services import NotFound

LISTS = {"cockpit/": "cockpit", "alertes/": "alertes", "carte/": "carte", "mesures/": "mesures",
         "taches/": "taches", "sorties/": "sorties", "vigilance/": "vigilance",
         "equipements/": "equipements", "robots/": "robots"}


@cache
def _load(name):
    with open(settings.FIXTURES_DIR / "principal" / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


def principal(name):
    return copy.deepcopy(_load(name))


class FakePrincipal:
    def __init__(self, overrides=None, empty=False):
        self.calls = []
        self.overrides = overrides or {}
        self.empty = empty

    def writes(self):
        return [c for c in self.calls if c[0] != "GET"]

    def __call__(self, method, path, body=None, params=None):
        self.calls.append((method, path, body, params))
        key = (method, path)
        if key in self.overrides:
            value = self.overrides[key]
            if isinstance(value, Exception):
                raise value
            return copy.deepcopy(value)
        if method == "GET":
            return self._get(path, params or {})
        if method == "POST":
            return self._post(path)
        if method == "PATCH":
            return {}
        raise AssertionError(f"unexpected {method} {path}")

    def _get(self, path, params):
        if path in LISTS:
            if self.empty:
                if path == "cockpit/":
                    return {"mesure": None, "alertes": [], "etat": "ok",
                            "taches": {"en_retard": 0, "a_faire": 0, "total": 0}, "vigilance": None,
                            "sortie": None, "robots": [], "contact": None, "contacts": [],
                            "profil_complet": False, "capteurs": {"meteo": "en_attente", "appareils": {}}}
                return []
            data = principal(LISTS[path])
            if path == "alertes/" and params.get("actives"):
                data = [a for a in data if not a["resolue"]]
            return data
        m = re.fullmatch(r"(alertes|taches|sorties)/(\d+)/", path)
        if m:
            name = {"alertes": "alertes", "taches": "taches", "sorties": "sorties"}[m[1]]
            row = next((r for r in ([] if self.empty else principal(name)) if r["id"] == int(m[2])), None)
            if row is None:
                raise NotFound("Pas trouvé.")
            return row
        raise AssertionError(f"unexpected GET {path}")

    def _post(self, path):
        m = re.fullmatch(r"alertes/(\d+)/acquitter/", path)
        if m:
            return dict(principal("alerte_acquittee"), id=int(m[1]))
        m = re.fullmatch(r"taches/(\d+)/realiser/", path)
        if m:
            return dict(principal("tache_realisee"), id=int(m[1]))
        if re.fullmatch(r"sorties/\d+/verifier/", path):
            return principal("sorties")[0]
        simple = {"capteurs/": {"ok": True}, "vigilance/": principal("vigilance_cree"),
                  "cockpit/signaler/": principal("signaler")}
        if path in simple:
            return simple[path]
        raise AssertionError(f"unexpected POST {path}")
