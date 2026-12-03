"""Offline response-contract tests: a bad response must not become a title search."""
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from unittest.mock import patch

import httpx

from scholar_cli.cli import main


class ResponseContractTests(unittest.TestCase):
    def check_failure(self, args, response):
        stderr, stdout = StringIO(), StringIO()
        with patch("scholar_cli.openalex.httpx.get", return_value=response) as get:
            with redirect_stderr(stderr), redirect_stdout(stdout):
                self.assertEqual(main(args), 1)
        get.assert_called_once()
        self.assertIn("OpenAlex", stderr.getvalue())
        self.assertEqual(stdout.getvalue(), "")

    def test_invalid_json_does_not_retry_a_doi_as_a_title(self):
        self.check_failure(["context", "10.1234/example"], httpx.Response(200, text="<html>"))

    def test_wrong_top_level_type_is_a_provider_error(self):
        self.check_failure(["context", "W123"], httpx.Response(200, json=[]))

    def test_invalid_results_container_is_not_an_empty_success(self):
        self.check_failure(["term", "--json"], httpx.Response(200, json={"results": {}}))

    def test_nonobject_result_is_a_provider_error(self):
        self.check_failure(["term"], httpx.Response(200, json={"results": [None]}))
