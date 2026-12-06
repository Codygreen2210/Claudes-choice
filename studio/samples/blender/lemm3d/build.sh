#!/bin/bash
# joins parts/*.py into lemm3d.py (the parts are the source; edit them, then run this)
cd "$(dirname "$0")" && cat parts/[0-9]*.py > lemm3d.py && python3 -c "import ast; ast.parse(open('lemm3d.py').read()); print('parse ok')"
