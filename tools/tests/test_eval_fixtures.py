"""Offline checks that every eval case still has the frozen inputs it was written against."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "evals"))

import enrich as en
import enrich_resolve as er
import run_enrich_eval as ree
import run_eval as re_triage


def test_triage_case_inputs_exist_in_fixtures():
    cases = re_triage.load_cases(None)
    assert cases
    missing = [rel for rel in re_triage.union_inputs(cases)
               if not (re_triage.FIXTURE_ROOT / rel).is_file()]
    assert missing == []


def test_enrich_case_items_exist_in_fixture_run():
    cases = ree.load_cases(None)
    assert cases
    ids = {item.id for item in en.load_triage_items(ree.DEFAULT_INPUT)}
    assert [i for i in ree.union_item_ids(cases) if i not in ids] == []


def test_enrich_fixture_state_predates_the_first_apply():
    index, pending, _rejected = ree.load_fixture_state()
    expected = {
        "Figure AI": "matched",
        "Apptronik": "pending_second_mention",
        "XPeng": "pending_first_mention",
    }
    actual = {name: er.resolve_entity(name, index, pending).kind for name in expected}
    assert actual == expected
