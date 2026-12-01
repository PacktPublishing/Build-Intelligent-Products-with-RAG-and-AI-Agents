import unittest
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from scripts.check_rls_isolation import check_isolation, main


class RlsCheckTests(unittest.TestCase):
    def client(self, owners):
        client = MagicMock()
        client.table.return_value.select.return_value.execute.return_value.data = [
            {"id": str(index), "user_id": owner} for index, owner in enumerate(owners)
        ]
        return client

    def check(self, first, second, second_id="b"):
        return check_isolation(first, SimpleNamespace(id="a"), second, SimpleNamespace(id=second_id))

    def test_owned_rows_pass_without_application_filters(self):
        first, second = self.client(["a", "a"]), self.client(["b"])
        self.assertEqual(self.check(first, second), (2, 1))
        for client in (first, second):
            client.table.assert_called_once_with("roasts")
            client.table.return_value.select.assert_called_once_with("id,user_id")
            client.table.return_value.select.return_value.execute.assert_called_once_with()

    def test_cross_owner_result_fails(self):
        for first, second in [(self.client(["a", "b"]), self.client(["b"])),
                              (self.client(["a"]), self.client(["b", "a"]))]:
            with self.assertRaisesRegex(ValueError, "another owner"):
                self.check(first, second)

    def test_empty_results_do_not_vacuously_pass(self):
        for first, second in [(self.client([]), self.client(["b"])),
                              (self.client(["a"]), self.client([]))]:
            with self.assertRaisesRegex(ValueError, "at least one"):
                self.check(first, second)

    def test_same_account_is_rejected_before_queries(self):
        first, second = self.client(["a"]), self.client(["a"])
        with self.assertRaisesRegex(ValueError, "distinct"):
            self.check(first, second, second_id="a")
        first.table.assert_not_called()
        second.table.assert_not_called()

    def test_provider_value_error_does_not_print_request_details(self):
        output = StringIO()
        with patch("scripts.check_rls_isolation.Path.exists", return_value=False), \
             patch.dict("os.environ", {"SUPABASE_URL": "https://example.supabase.co",
                                       "SUPABASE_KEY": "sb_publishable_example"}), \
             patch("builtins.input", return_value="reader@example.com"), \
             patch("scripts.check_rls_isolation.getpass", return_value="test-password"), \
             patch("scripts.check_rls_isolation.create_supabase_client",
                   side_effect=ValueError("private-request-detail")), \
             redirect_stdout(output):
            self.assertEqual(main(), 1)
        self.assertIn("ValueError", output.getvalue())
        self.assertNotIn("private-request-detail", output.getvalue())
        self.assertNotIn("test-password", output.getvalue())
