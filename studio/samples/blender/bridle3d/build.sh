#!/bin/bash
# joins parts/*.py into bridle3d.py (the parts are the source; edit them, then run this)
cd "$(dirname "$0")" && cat parts/[0-9]*.py > bridle3d.py && python3 -c "import ast; ast.parse(open('bridle3d.py').read()); print('parse ok')"
