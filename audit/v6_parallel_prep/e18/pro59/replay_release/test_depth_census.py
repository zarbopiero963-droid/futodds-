import unittest
from depth_census import number,classify_book

class DepthTest(unittest.TestCase):
    def test_numeric_size_categories_are_distinct(self):
        for v,w in [(0,"zero"),("0.0","zero"),(None,"null"),(True,"invalid"),(" ","invalid"),("nan","nonfinite"),("-0.4","negative"),("1.2","positive")]:
            self.assertEqual(number(v)[0],w)
        self.assertEqual(number(None,present=False),("missing_key",None))

    def test_distinct_usable_prices_not_row_count(self):
        book=[{"price":2,"size":5},{"price":"2.00","size":20},{"price":3,"size":0},
              {"price":4},{"price":1,"size":"3"},{"price":5,"size":"inf"}]
        r=classify_book(book)
        self.assertEqual(r["books_nonempty"],1)
        self.assertEqual(r["books_multiple_raw_levels"],1)
        self.assertEqual(r["books_multiple_distinct_positive_price_levels"],0)
        self.assertEqual(r["positive_valid_levels"],2)
        self.assertEqual(r["size_zero"],1)
        self.assertEqual(r["size_missing_key"],1)
        self.assertEqual(r["size_nonfinite"],1)

    def test_open_vs_empty_is_not_fill_result(self):
        self.assertEqual(classify_book([])["books_nonempty"],0)
        self.assertEqual(classify_book([{"price":2,"size":1},{"price":3,"size":1}])[
            "books_multiple_distinct_positive_price_levels"],1)

if __name__=="__main__":
    unittest.main()
