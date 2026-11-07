import io
import os
import unittest
from unittest.mock import patch

import osc.commandline
import osc.core

from .common import GET, OscTestCase


FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "linkpac_fixtures")


class TestLinkPac(OscTestCase):
    def setUp(self):
        super().setUp(copytree=False)

    def _get_fixtures_dir(self):
        return FIXTURES_DIR

    def _link_pac_rev_vrev(self, link_pac):
        self.assertEqual(link_pac.call_count, 1)
        args = link_pac.call_args[0]
        return args[5], args[9]

    @GET("http://localhost/source/srcprj/srcpkg?rev=latest&expand=1", file="srcpkg_filesremote")
    @patch("osc.core.link_pac")
    def test_current(self, link_pac):
        """--current uses the numeric revision if the source package is not a link"""
        self._run_osc("linkpac", "--current", "srcprj", "srcpkg", "tgtprj")
        self.assertEqual(self._link_pac_rev_vrev(link_pac), ("42", None))

    @GET("http://localhost/source/srcprj/srcpkg?rev=latest&expand=1", file="srcpkg_filesremote")
    @patch("osc.core.link_pac")
    def test_md5_current(self, link_pac):
        """--md5 --current uses the srcmd5 of the latest revision"""
        self._run_osc("linkpac", "--md5", "--current", "srcprj", "srcpkg", "tgtprj")
        self.assertEqual(self._link_pac_rev_vrev(link_pac), ("f" * 32, "1"))

    @GET("http://localhost/source/srcprj/srcpkg?rev=42&expand=1", file="srcpkg_filesremote")
    @patch("osc.core.link_pac")
    def test_md5_revision(self, link_pac):
        """--md5 --revision converts a numeric revision to its srcmd5"""
        self._run_osc("linkpac", "--md5", "--revision", "42", "srcprj", "srcpkg", "tgtprj")
        self.assertEqual(self._link_pac_rev_vrev(link_pac), ("f" * 32, "1"))

    @patch("osc.core.link_pac")
    def test_md5_without_revision(self, link_pac):
        """--md5 without --current or --revision is rejected"""
        with patch("sys.stderr", new_callable=io.StringIO) as stderr:
            self._run_osc("linkpac", "--md5", "srcprj", "srcpkg", "tgtprj")
        self.assertIn("The --md5 option requires --current or --revision", stderr.getvalue())
        link_pac.assert_not_called()

    @patch("osc.core.link_pac")
    def test_md5_new_package(self, link_pac):
        """--md5 --new-package is rejected"""
        with patch("sys.stderr", new_callable=io.StringIO) as stderr:
            self._run_osc("linkpac", "--md5", "--current", "--new-package", "srcprj", "srcpkg", "tgtprj")
        self.assertIn("The --md5 and --new-package options are mutually exclusive", stderr.getvalue())
        link_pac.assert_not_called()


if __name__ == "__main__":
    unittest.main()
