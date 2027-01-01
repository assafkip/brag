"""The end of `validate` is what asks for kipi/road (ASK-3829). Renamed or removed, no pull request
of this public repository gets its answer, and the required check holds every one of them."""
import re
from pathlib import Path

FLOWS = Path(__file__).resolve().parent.parent / ".github/workflows"


def test_road_listens_for_the_end_of_the_tests_workflow():
    flow = FLOWS / "validate.yml"
    assert flow.is_file(), "no tests workflow, so nothing asks for kipi/road"
    name = re.search(r"(?m)^name: (.+)$", flow.read_text())[1]
    heard = re.search(r"(?m)^  workflow_run:\n    workflows: \[(.+)\]$", (FLOWS / "road.yml").read_text())[1]
    assert name in [w.strip().strip('"') for w in heard.split(",")]
    assert re.search(r"(?m)^  pull_request:", flow.read_text()), "it does not run on a pull request"
