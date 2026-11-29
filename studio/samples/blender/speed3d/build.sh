#!/bin/bash
# joins parts/*.py into speed3d.py (the parts are the source; edit them, then run this)
cd "$(dirname "$0")" && cat parts/[0-9]*.py > speed3d.py && python3 -c "import ast; ast.parse(open('speed3d.py').read()); print('parse ok')"
