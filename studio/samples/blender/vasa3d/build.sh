#!/bin/bash
# joins parts/*.py into vasa3d.py (the parts are the source; edit them, then run this)
cd "$(dirname "$0")" && cat parts/[0-9]*.py > vasa3d.py && python3 -c "import ast; ast.parse(open('vasa3d.py').read()); print('parse ok')"
