#!/bin/bash
# joins parts/*.py into flan3d.py (the parts are the source; edit them, then run this)
cd "$(dirname "$0")" && cat parts/[0-9]*.py > flan3d.py && python3 -c "import ast; ast.parse(open('flan3d.py').read()); print('parse ok')"
