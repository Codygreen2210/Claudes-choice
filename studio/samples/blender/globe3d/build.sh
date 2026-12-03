#!/bin/bash
# joins parts/*.py into globe3d.py (the parts are the source; edit them, then run this)
cd "$(dirname "$0")" && cat parts/[0-9]*.py > globe3d.py && python3 -c "import ast; ast.parse(open('globe3d.py').read()); print('parse ok')"
