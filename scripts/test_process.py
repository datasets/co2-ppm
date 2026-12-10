import unittest
import tempfile
from pathlib import Path
import process


class ParserTests(unittest.TestCase):
    def test_monthly_columns_and_sentinels_survive(self):
        rows = process.parse('co2_mm_mlo', '# note\n\n1958 3 1958.2027 315.71 314.44 -1 -9.99 -0.99\n')
        self.assertEqual(rows, [['1958-03', '1958.2027', '315.71', '314.44', '-1', '-9.99', '-0.99']])

    def test_global_uncertainty_stays_in_its_column(self):
        self.assertEqual(process.parse('co2_mm_gl', '1979 1 1979.042 336.56 0.10 335.92 0.09')[0],
                         ['1979-01', '1979.042', '336.56', '0.10', '335.92', '0.09'])

    def test_comments_and_blank_lines_are_ignored(self):
        self.assertEqual(process.parse('co2_gr_mlo', '# comment\n\n1959 0.94 0.11\n\n'), [['1959','0.94','0.11']])

    def test_bad_sources_fail_closed(self):
        for text in ['# empty', '<html>error</html>', '1959 1', '1959 NaN 0.11',
                     '1959 0.94 0.11\n1959 1.0 0.11', '1960 1.0 0.11\n1959 0.94 0.11']:
            with self.subTest(text=text), self.assertRaises(ValueError):
                process.parse('co2_gr_mlo', text)
        with self.assertRaises(ValueError):
            process.parse('co2_mm_gl', '1979 13 1979.042 336.56 0.10 335.92 0.09')


class BuildTests(unittest.TestCase):
    def test_bad_last_source_keeps_every_output_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sources = root / 'source'
            sources.mkdir()
            (root / 'data').mkdir()
            for name in process.HEADERS:
                sample = ('1958 3 1958.2027 315.71 314.44 -1 -9.99 -0.99' if name == 'co2_mm_mlo'
                          else '1979 1 1979.042 336.56 0.10 335.92 0.09' if name == 'co2_mm_gl'
                          else '1959 0.94 0.11')
                (sources / (name + '.txt')).write_text(sample)
                (root / 'data' / (name.replace('_', '-') + '.csv')).write_text('existing data')
            (sources / 'co2_gr_gl.txt').write_text('<html>bad download</html>')
            with self.assertRaises(ValueError):
                process.build(sources, root)
            self.assertTrue(all(p.read_text() == 'existing data' for p in (root / 'data').iterdir()))
            self.assertFalse((root / 'archive').exists())
