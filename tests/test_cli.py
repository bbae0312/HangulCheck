import io
import json
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from hangulcheck.__main__ import main
from hangulcheck.files import load_cases, load_predictions
from demo import run


class CommandTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.out = root/"results"
        self.cases, self.old, self.new = [root/(name + ".csv") for name in ("cases","old","new")]
        self.cases.write_text("id,category,input,expected\na,TIME,3시,세 시\n",encoding="utf-8-sig")
        self.old.write_text("id,output\na,세 시\n",encoding="utf-8")
        self.new.write_text("id,output\na,삼 시\n",encoding="utf-8")

    def invoke(self, *flags):
        args = [str(self.cases),str(self.old),str(self.new),"--out",str(self.out),*flags]
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return main(args)

    def test_strict_mode_is_opt_in(self):
        self.assertEqual(self.invoke(),0)
        self.assertEqual(self.invoke("--fail-on-regression"),1)
        self.assertTrue((self.out/"report.json").exists())
        self.new.write_text("id,output\na,세 시\n",encoding="utf-8")
        self.assertEqual(self.invoke("--fail-on-regression"),0)

    def test_blank_output_and_zero_pairs(self):
        self.new.write_text("id,output\na,   \n",encoding="utf-8")
        self.assertEqual(self.invoke(),2)
        data = json.loads((self.out/"report.json").read_text(encoding="utf-8"))
        self.assertEqual(data["summary"]["paired"],0)
        self.assertEqual(data["rows"][0]["status"],"missing")

    def test_duplicate_prediction(self):
        self.new.write_text("id,output\na,세 시\n a,삼 시\n",encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            load_predictions(self.new)

    def test_malformed_case_tables(self):
        for rows in ["", "a,A,1,\n", "a,A,1,일|\n", "a,A,1\n",
                     "a,A,1,일\na,A,2,이\n", "a,A,1,일,x\n"]:
            self.cases.write_text("id,category,input,expected\n"+rows,encoding="utf-8")
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                load_cases(self.cases)

    def test_wrong_header(self):
        self.old.write_text("id,answer\na,세 시\n",encoding="utf-8")
        self.assertEqual(self.invoke(),2)

    def test_report_escapes_input(self):
        self.new.write_text("id,output\na,<em>예시</em>\n",encoding="utf-8")
        self.assertEqual(self.invoke(),0)
        html = (self.out/"report.html").read_text(encoding="utf-8")
        self.assertIn("&lt;em&gt;예시&lt;/em&gt;",html)
        self.assertNotIn("<em>예시</em>",html)

    def test_demo_can_be_extended(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(run(self.out),0)
        data = json.loads((self.out/"report.json").read_text(encoding="utf-8"))
        self.assertTrue(data["demo"])
        self.assertGreaterEqual(data["summary"]["paired"],24)
        self.assertEqual(data["summary"]["missing"],0)
