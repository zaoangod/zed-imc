import re
import subprocess
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
QUERIES = PROJECT / "languages" / "imc"
GRAMMAR = PROJECT / "tree-sitter-imc"


def query(name, source, *options):
    with tempfile.TemporaryDirectory() as directory:
        sample = Path(directory) / "example.imc"
        sample.write_text(source, encoding="utf-8")
        return subprocess.run(
            ["tree-sitter", "query", *options, QUERIES / f"{name}.scm", sample],
            cwd=GRAMMAR, capture_output=True, text=True, check=True,
        ).stdout


class ZedQueryTests(unittest.TestCase):
    def test_string_scope_at_missing_quote(self):
        for source in ['key = "', 'key = "文字 ', 'key = "a\\n']:
            with self.subTest(source=source):
                end = len(source.encode("utf-8"))
                # Zed searches one byte on each side of the cursor for an override.
                window = f"{end - 1}:{end + 1}"
                matches = query("overrides", source, "--byte-range", window)
                self.assertIn(f"string.inclusive, start: (0, {end}), end: (0, {end})", matches)

    def test_string_scope_ends_after_real_quote(self):
        self.assertNotIn("string.inclusive", query("overrides", 'key = "done"'))

    def test_invalid_escape_does_not_highlight_string_contents_as_keys(self):
        matches = query("highlights", r'app.name = "bad\x and more"')
        properties = re.findall(r" - property, .*?, text: `([^`]+)`", matches)
        self.assertEqual(properties, ["app", "name"])


if __name__ == "__main__":
    unittest.main()
