"""Shared test helpers (everyone may use, change only by agreement)."""

from explorer.services import fixture

load_fixture = fixture


def keys(value):
    """Nested key structure of a service output, used to compare with fixtures."""
    if isinstance(value, list):
        return [keys(value[0])] if value else []
    if isinstance(value, dict):
        return {k: keys(v) for k, v in value.items()}
    return None


class ShapeMixin:
    """assertSameShape(real_output, module, fixture_name)."""

    def assertSameShape(self, real, module, name):
        expected = keys(load_fixture(module, name))
        got = keys(real)
        if got == [] or expected == []:
            self.assertIsInstance(real, list)
            return
        self.assertEqual(got, expected)
