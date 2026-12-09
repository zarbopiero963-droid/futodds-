import ast
import unittest
from issue1_matrix import idx, issue_labels, locate

class MatrixTests(unittest.TestCase):
    def setUp(self):
        self.body="\n".join(f"| {i} | Formula {i} |" for i in range(1,284))

    def test_exact_name_count_excludes_unlisted_ids(self):
        result=issue_labels({"number":1,"comments":1,"body":self.body},[{"id":123}])
        self.assertEqual(len(result),283)
        self.assertNotIn("327",result)

    def test_source_disagreements_require_review(self):
        for issue,comments in [
            ({"number":1,"comments":1,"body":self.body},[]),
            ({"number":1,"comments":0,"body":self.body+"\n| 283 | duplicate |"},[]),
            ({"number":1,"comments":0,"body":self.body+"\n| 284 | unexpected |"},[]),
            ({"number":2,"comments":0,"body":self.body},[]),
        ]:
            with self.subTest(issue=issue["number"]), self.assertRaises(ValueError):
                issue_labels(issue,comments)

    def test_ast_locates_class_method_and_does_not_count_import_as_implementation(self):
        tree=ast.parse("from z import ghost\nclass Model:\n  def evaluate(self): pass\n")
        self.assertEqual(locate(tree,"Model.evaluate").lineno,3)
        self.assertIsNone(locate(tree,"ghost"))
        self.assertIsInstance(locate(tree,"Model"),ast.ClassDef)
