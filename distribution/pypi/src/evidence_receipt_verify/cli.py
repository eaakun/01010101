"""Console entry point: same forms and exit codes as the script."""
import sys

from . import _verifier


def main_entry() -> None:
    sys.exit(_verifier.main(sys.argv))
