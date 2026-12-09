import unittest
from datetime import datetime,timezone

from e08_id20_all_cohorts import group_eligible,chunks


def row(key, **overrides):
    data={"country":"Italy","competition":"Serie A","season":"2024/25",
          "kickoff":datetime(2025,1,1,tzinfo=timezone.utc),"match_entity_id":key,
          "entity_confidence":"CERTAIN","is_tbc":False,"is_primary":True,
          "is_eval_eligible":True,"status":"FT","home_goals":0,"away_goals":1}
    data.update(overrides)
    return data


class AllCohortsTests(unittest.TestCase):
    def test_exact_source_labels_and_all_input_duplicate_guard(self):
        rows=[row("ok"),row("dupe"),row("dupe",is_primary=False),
              row("separate",competition="serie a"),
              row("whitespace",competition="Serie A "),row("nokick",kickoff=None)]
        groups,blocked,total=group_eligible(rows)
        self.assertEqual(total,6)
        self.assertEqual({k[1] for k in groups},{"Serie A","serie a"})
        self.assertEqual(blocked,{"NOT_PRIMARY_ELIGIBLE_FINAL":1,"NO_EXACT_SOURCE_COHORT":1,
                                  "NO_RECORDED_SORT_CLOCK":1,"DUPLICATE_LOCAL_ID_IN_FULL_INPUT":1})

    def test_order_and_chunk_coverage_deterministic_at_tied_clocks(self):
        seq=[row("z"),row("a"),row("m"),row("b"),row("q")]
        a=list(chunks(group_eligible(seq)[0],2))
        b=list(chunks(group_eligible(reversed(seq))[0],2))
        self.assertEqual(a,b)
        self.assertEqual([len(x[2]) for x in a],[2,2,1])
        self.assertEqual([x[1] for x in a],[0,1,2])
        self.assertEqual([r[1] for x in a for r in x[2]],["a","b","m","q","z"])

    def test_chunk_hard_limit_and_no_conflicting_members(self):
        groups,_,_=group_eligible([row("ok")])
        with self.assertRaises(ValueError):
            list(chunks(groups,2001))
        key=next(iter(groups))
        groups[key].append(groups[key][0])
        with self.assertRaises(ValueError):
            list(chunks(groups,1))
