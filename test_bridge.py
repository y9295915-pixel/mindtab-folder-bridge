import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from folder_bridge import convert

ROOT = Path(__file__).resolve().parent
A = '<DT><A HREF="https://example.org/" ADD_DATE="10">A &amp; B</A>'
F = '<DT><H3>中文</H3><DL>' + A + '</DL>'
BAR = '<DT><H3 PERSONAL_TOOLBAR_FOLDER="true">Bar</H3><DL>' + F + '</DL>'


def doc(body):
    return '<DL><p>' + body + '</DL><p>'


class Tests(unittest.TestCase):
    def test_folder_and_loose(self):
        html, count = convert(doc(F + A.replace('org/', 'org/x')))
        self.assertEqual(count, 2)
        self.assertIn('中文', html)
        self.assertIn(A, html)
        self.assertEqual(html.count('<H3'), 2)
        self.assertEqual(convert(html)[0], html)

    def test_mixed_toolbar(self):
        html, _ = convert(doc(BAR + F.replace('org/', 'org/2').replace('中文','Bar')))
        self.assertEqual(html.count('PERSONAL_TOOLBAR_FOLDER'), 1)
        self.assertEqual(html.count('<H3'), 3)
        self.assertIn('<H3>Bar</H3>', html)

    def test_invalid(self):
        for bad in ['', '<DL>', doc(''), doc(F + A), doc(A.replace('https:', 'file:')),
                    doc('<script>alert(1)</script>'+A), doc('<DT><H3>x</H3>'+A),
                    doc('<DT><H3></H3><DL>'+A+'</DL>'), doc(A)[:-8]]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                convert(bad)

    def test_limit(self):
        body = ''.join(A.replace('org/', f'org/{i}') for i in range(2000))
        self.assertEqual(convert(doc(body))[1], 2000)
        with self.assertRaises(ValueError):
            convert(doc(body+A))

    def test_escape(self):
        html, _ = convert(doc(A.replace('ADD_DATE', 'onclick="x" ADD_DATE')
                              .replace('A &amp; B', '&lt;script&gt;')))
        self.assertNotIn('onclick', html)
        self.assertIn('&lt;script&gt;', html)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d)/'原件.html'
            src.write_text(doc(F), encoding='utf-8-sig')
            before = src.read_bytes()
            out = Path(d)/'copy.html'
            cmd = [sys.executable, ROOT/'folder_bridge.py', src, out]
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertEqual(out.read_bytes(), convert(doc(F))[0].encode())
            out.write_bytes(b'keep')
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(out.read_bytes(), b'keep')
            self.assertEqual(src.read_bytes(), before)
