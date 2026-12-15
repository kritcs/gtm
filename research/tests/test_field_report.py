"""Synthetic fixtures only. Never load stored panels."""
from io import StringIO
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.field_report import HEADER, report


def render(rows):
    return report(StringIO(HEADER + "\n" + rows))


def test_cli_example_and_distinct_denominators(tmp_path):
    command = [sys.executable, "-B", str(Path(__file__).resolve().parents[1] / "scripts/field_report.py")]
    example = subprocess.check_output(command + ["--example"], text=True)
    assert example.startswith(HEADER + "\n")
    path = tmp_path / "input.csv"
    path.write_text(example, encoding="utf-8-sig")
    output = subprocess.check_output(command + [str(path)], text=True)
    assert "Swap coverage **3/4**" in output
    assert "| 3 | 2 | 1 | 3 |" in output
    assert "| Temporal | 50.00% | 1 | 3 | 3 | 4 | 1 |" in output
    # The tied singleton adds two R hits. The matched fixed totals tie at one.
    assert "| Temporal | K (primary) | 2 | -1 | 1 | 1.5 |" in output
    assert "| Temporal | Fair coin | 3 | 0 | 1 | 1.5 |" in output
    assert "| Temporal | R | 4 | 1 | 1 | 1.5 |" in output


def test_pooled_counts_split_and_source_isolation():
    output = render("a,d,p,0,0,1,0\na,d,q,0,20,0,0\nb,d,p,0,0,0,0\n")
    a, b = output.split("## b")
    # One K hit survives half the draws and can only be won on a tie.
    assert "| Split | 25.00% | 0.5 | 10 | 10 | 10.5 | 0.5 |" in a
    assert "| Split | K (primary) | 10.5 | 0.5 | 0.5 | 10.5 |" in a
    assert "| Split | Fair coin | 10.25 | 0.25 | 0.25 | 7.75 |" in a
    assert "| Split | R | 10 | 0 | 0 | 5 |" in a
    assert "Swap coverage **0/1**" in b and "**Warning**" in b
    assert "| Temporal | K (primary) | 0 | 0 | N/A | N/A |" in b


@pytest.mark.parametrize("rows", [
    "", "a,d,p,1,2,3", "a,d,p,1,2,3,4,5", "a,d,p,20,0,1,0", "a,d,p,0,1,0,20",
    "a,d,p,0,-1,0,0", "a,d,p,1.0,0,0,0", "a,d,p,1_0,0,0,0", "a,d,p,,0,0,0",
    ",d,p,0,0,0,0", "a,,p,0,0,0,0", "a,d, ,0,0,0,0", "a,d ,p,0,0,0,0",
    "a,d,p,0,0,0,0\na,d,p,0,0,0,1",
])
def test_invalid_rows(rows):
    with pytest.raises(ValueError):
        render(rows)


def test_wrong_header():
    with pytest.raises(ValueError, match="header"):
        report(StringIO("source,date,product,R0,K0,K1,R1\na,d,p,0,0,0,0"))
