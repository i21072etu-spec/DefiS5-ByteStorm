"""Owner: Mohamed (docs/roles/ROLE-database.md, task 3).

Resets and recreates the data of all three modules (same story as docs/fixtures/).
"""

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Reset and seed the Namib mission data (all modules)."

    def handle(self, *args, **options):
        raise NotImplementedError("Mohamed, task 3: write the seed")
