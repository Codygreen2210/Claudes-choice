import os; print(*[j for j in range(112) if not os.path.exists(f'/root/vt/doc7/seg/{j:03d}.mp4') and not os.path.exists(f'/root/vt/doc7/seg/{j:03d}.mp4.lock')][-4:])
