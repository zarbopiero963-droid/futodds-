import unittest
import pyarrow as pa
from pl10_market_coverage import valid_price,unit_probability,percent_scale_candidate,market_fields,conj,n,MARKETS
class SimpleTest(unittest.TestCase):
 def test_decimal_price(self):
  self.assertEqual(valid_price(pa.array([None,float("nan"),float("inf"),-3.,1.,1.001,2.])).to_pylist(),
                   [False,False,False,False,False,True,True])
 def test_probability_scale_separate(self):
  self.assertEqual(unit_probability(pa.array([None,float("nan"),float("-inf"),-1.,0.,1.,50.])).to_pylist(),
                   [False,False,False,False,True,True,False])
  self.assertEqual(percent_scale_candidate(pa.array([None,float("inf"),1.,1.001,100.,100.1])).to_pylist(),
                   [False,False,False,True,True,False])
 def test_missing_market_schema(self):
  self.assertEqual(market_fields({"odds_over_2.5"},"odds_",("over_2.5","under_2.5"))[-1],"PARTIAL_SCHEMA")
  self.assertEqual(market_fields({"prob_corners_over_9.5"},"odds_",MARKETS["FT_CORNERS_9.5"][1])[-1],"FIELD_ABSENT")
  left=valid_price(pa.array([2.,None,2.]));right=valid_price(pa.array([2.,2.,None]))
  self.assertEqual(n(conj(left,right)),1)
if __name__=="__main__":unittest.main()
