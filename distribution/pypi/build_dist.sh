#!/bin/sh
# Build the staged wheel and sdist locally. No index is contacted
# and nothing is uploaded; publication follows RELEASE_CHECKLIST.md.
set -eu
cd "$(dirname "$0")"
python3 -m pip wheel --no-build-isolation --no-deps -w dist .
python3 setup.py -q sdist --dist-dir dist
ls -l dist
