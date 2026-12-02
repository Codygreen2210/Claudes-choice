#!/bin/bash
# joins parts/*.py into plague3d.py (the parts are the source; edit them, then run this)
cd "$(dirname "$0")" && cat parts/[0-9]*.py > plague3d.py && python3 -c "import ast; ast.parse(open('plague3d.py').read()); print('parse ok')"
