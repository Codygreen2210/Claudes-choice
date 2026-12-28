cd /root/vt/doc7   # a fresh worker every few shots, so memory never piles up
while :; do T=$(python3 tools/todo.py $1); [ -z "$T" ] && break; OMP_NUM_THREADS=1 python3 tools/fin.py $T; done; echo LOOPDONE
