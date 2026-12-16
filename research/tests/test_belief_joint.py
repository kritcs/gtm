"""Keep the originally frozen registration 60 cases in the regression suite."""

from scripts.joint_constructed import test_j1, test_j5
from scripts.joint_brute import test_j2, test_j3
from scripts.joint_rehearsal import test_j4

__all__ = ["test_j1", "test_j2", "test_j3", "test_j4", "test_j5"]
