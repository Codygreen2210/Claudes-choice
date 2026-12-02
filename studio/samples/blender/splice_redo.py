# Join a farm render with a redo job: python3 splice_redo.py DIR [order.json]
#   DIR/r_main/clip_XXXXX.mp4 (the full render), DIR/r_fix/clip_XXXXX.mp4 (the redo; clip_{10k} holds order[k*10 : k*10+10]),
#   DIR/redo_fix_order.json (the frame list). Re-encodes only the main clips that hold redone frames, then joins all -> DIR/shot.mp4
import sys, os, json, glob, shutil, subprocess, tempfile
D = sys.argv[1]; L = json.load(open(sys.argv[2] if len(sys.argv) > 2 else f'{D}/redo_fix_order.json'))
src = {f: (k // 10, k % 10) for k, f in enumerate(L)}
def run(*a): subprocess.run(a, check=True)
def nframes(c): return int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', c]).strip())
os.makedirs(f'{D}/r_join', exist_ok=True); out = []; total = 0
for c in sorted(glob.glob(f'{D}/r_main/clip_*.mp4')):
    s = int(os.path.basename(c)[5:-4]); n = nframes(c); total += n
    need = [f for f in range(s, s + n) if f in src]
    if not need: out.append(os.path.abspath(c)); continue
    t = tempfile.mkdtemp(dir=D); run('ffmpeg', '-loglevel', 'error', '-i', c, '-start_number', str(s), f'{t}/%05d.png')
    for k in sorted({src[f][0] for f in need}):
        u = tempfile.mkdtemp(dir=D); run('ffmpeg', '-loglevel', 'error', '-i', f'{D}/r_fix/clip_{k * 10:05d}.mp4', f'{u}/%02d.png')
        for i, p in enumerate(sorted(os.listdir(u))):
            f = L[k * 10 + i]
            if s <= f < s + n: os.replace(f'{u}/{p}', f'{t}/{f:05d}.png')
        shutil.rmtree(u)
    o = os.path.abspath(f'{D}/r_join/clip_{s:05d}.mp4')
    run('ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-start_number', str(s), '-i', f'{t}/%05d.png', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-pix_fmt', 'yuv420p', o)
    shutil.rmtree(t); out.append(o)
open(f'{D}/join.txt', 'w').write(''.join(f"file '{o}'\n" for o in out))
run('ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{D}/join.txt', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-r', '30', f'{D}/shot.mp4')
print('clips', len(out), 'frames', total, 'shot frames', nframes(f'{D}/shot.mp4'))
