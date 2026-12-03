"""Adapters to the principal app ("defi2018", Django REST) for the terminal.

cockpit, missions and vigilance expose the same functions and return shapes as
explorer.services.<module>, but read and write through the principal app's public
REST API (client.py). Mapping: docs/ui-polish/principal-mapping.md.
"""
