import tempfile
from pathlib import Path
import unittest

import dependency_impact as d

def source(i, depends=()):
    return {"slot_id":i,"dependencies":list(depends),"implementation_module":"futodds.science.base"}

class GraphTests(unittest.TestCase):
    def test_reverse_closure_through_conceptual_cycle(self):
        consumer={"1":{"2"},"2":{"1","3"},"3":set(),"4":{"2"},"9":set()}
        self.assertEqual(d.closure({"3"},d.reverse(consumer)), {"1","2","3","4"})
        self.assertEqual(d.cyclic_groups(consumer), [["1","2"]])

    def test_cycles_of_union_must_not_certify_order(self):
        cat={"slots":[source("1",("2",)),source("2")]}
        _,_,_,g,layers,_,_=d.build(cat,{"entries":[]},{"entries":[]},integration={"2":{"1"}},expected=2)
        self.assertEqual(d.cyclic_groups(g),[["1","2"]])
        self.assertFalse(d.cyclic_groups(layers["catalog"]))

    def test_dangling_edge_and_duplicate_id_rejected(self):
        with self.assertRaisesRegex(ValueError,"unknown dependency"):
            d.build({"slots":[source("1",("3",))]},{"entries":[]},{"entries":[]},integration={},expected=1)
        with self.assertRaisesRegex(ValueError,"duplicate"):
            d.unique([source("1"),source("1")],"slot_id")

    def test_signed_off_registry_selectors_are_exact(self):
        rv={"symbol":"src/futodds/science/base.py::function","oracle":"tests/unit/test_oracle.py","case_counts":{"test_case":2}}
        self.assertEqual(d.selector(rv)[1],("tests/unit/test_oracle.py::test_case",))
        with self.assertRaises(ValueError):
            d.selector({**rv,"oracle":"tests/../../bad.py"})

    def test_relative_import_and_unresolved_dynamic_import_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            base=root/"src/futodds/science"
            base.mkdir(parents=True)
            (base/"up.py").write_text("x=1\n")
            (base/"down.py").write_text("from . import up\n__import__('later')\n")
            graph,dynamic=d.imports(root)
            self.assertEqual(graph["src/futodds/science/down.py"],{"src/futodds/science/up.py"})
            self.assertIn("src/futodds/science/down.py",dynamic)
