#!/bin/bash
# joins parts/*.py into mort3d.py (the parts are the source; edit them, then run this)
cd "$(dirname "$0")" && cat parts/[0-9]*.py > mort3d.py && python3 -c "import ast; ast.parse(open('mort3d.py').read()); print('parse ok')"
