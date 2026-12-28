import unittest
from form_qa import inspect_html


class TestFormQA(unittest.TestCase):
    def test_distinguishes_search_empty_rating_from_intake(self) -> None:
        html = """
        <html lang="en"><body>
          <form><input type="text" name="q"><input type="submit"></form>
          <form></form>
          <form><input type="number" name="rating"><input type="email" name="email"></form>
          <form><input type="text" name="ap_name" id="n"><input type="text" name="ap_doctor"></form>
        </body></html>
        """
        r = inspect_html(html)
        self.assertEqual(r["total_form_tags"], 4)
        self.assertEqual(r["intake_form_count"], 1)
        kinds = [f["kind"] for f in r["forms"]]
        self.assertEqual(kinds, ["search", "empty", "feedback_rating", "intake_or_contact"])
        self.assertIn("unlabeled_form_inputs:1", r["findings"])

    def test_preserves_full_copyright_range(self) -> None:
        html = "<html><footer>Copyright &copy; 2013-2022. All Rights Reserved</footer></html>"
        r = inspect_html(html)
        self.assertEqual(r["copyright_ranges"], ["2013-2022"])
        self.assertIn("missing_html_lang_attribute", r["findings"])

    def test_detects_arabic_without_rtl_and_whatsapp_duplication_risk(self) -> None:
        html = '<html lang="ar"><body>' + ('مرحبا بكم في خدماتنا الرقمية الحديثة ' * 5) + '<a href="https://wa.me/97312345">WA</a><form><input name="name"></form></body></html>'
        r = inspect_html(html)
        self.assertTrue(r["has_arabic_or_urdu"])
        self.assertIn("arabic_or_urdu_text_without_dir_rtl", r["findings"])
        self.assertIn("whatsapp_and_form_coexist_check_duplicate_handling", r["findings"])

    def test_filters_asset_false_positive_emails(self) -> None:
        html = '<html lang="en"><img src="flags@2x.webp"><a href="mailto:info@acme.com">Mail</a><script src="sweetalert2@11.js"></script></html>'
        r = inspect_html(html)
        self.assertEqual(r["clean_emails"], ["info@acme.com"])



    def test_ignores_script_copyright_comment(self):
        html = '<html lang="en"><body><script>var x={copyright:"© 2021 Denis Pushkarev (zloirock.ru)"};</script><footer>Copyright © 2026 Example Ltd</footer></body></html>'
        res = inspect_html(html)
        self.assertEqual(res["copyright_ranges"], ["2026"])


if __name__ == "__main__":
    unittest.main()


class TestBilingualSwitcherGuard(unittest.TestCase):
    def test_single_arabic_switcher_link_not_flagged(self) -> None:
        html = '<html lang="en" dir="ltr"><body><a href="/ar">العربية</a><p>English page content.</p></body></html>'
        r = inspect_html(html)
        self.assertNotIn("arabic_or_urdu_text_without_dir_rtl", r["findings"])
