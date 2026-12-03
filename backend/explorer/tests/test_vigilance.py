"""Owner: Person C (docs/roles/ROLE-front-flair.md, task 8). Keep test_shapes green."""

from django.test import TestCase

from explorer.services import Invalid, vigilance
from explorer.tests.helpers import ShapeMixin


class VigilanceShapeTests(ShapeMixin, TestCase):
    # TODO(Person C, task 8): call_command("seed_namib") in setUpTestData once it exists.

    def test_shapes(self):
        test = vigilance.get_test()
        self.assertSameShape(test, "vigilance", "get_test")
        self.assertSameShape(vigilance.submit_test("b,a,a", test["test_id"], "terminal"),
                             "vigilance", "submit_test")
        self.assertSameShape(vigilance.hq_report(), "vigilance", "hq_report")
        self.assertSameShape(vigilance.summary(), "vigilance", "summary")

    def test_malformed_answers(self):
        with self.assertRaises(Invalid):
            vigilance.submit_test("b,z", None, "web")
