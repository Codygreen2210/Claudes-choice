# forced choice check of one narration line: python3 force.py DIR line "choice a" "choice b" ...  -- prints the phrasing pocketsphinx finds closest (all words must be in cmudict)
import sys, os, json, numpy as np, soundfile as sf, librosa, tempfile
from pocketsphinx import Decoder, get_model_path
d, i, ch = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; mp = get_model_path()
g = tempfile.NamedTemporaryFile('w', suffix='.jsgf', delete=False)
g.write('#JSGF V1.0;\ngrammar g;\npublic <s> = ' + ' | '.join(f'( {c} )' for c in ch) + ' ;\n'); g.close()
dec = Decoder(hmm=os.path.join(mp, 'en-us', 'en-us'), dict=os.path.join(mp, 'en-us', 'cmudict-en-us.dict'), jsgf=g.name, loglevel='FATAL')
y, sr = sf.read(f'{d}/narration.wav'); y = y if y.ndim == 1 else y.mean(1); T = json.load(open(f'{d}/times.json'))
a, b = T['voice'][i]; seg = y[int((a - 0.05) * sr):int((b + 0.05) * sr)]
dec.start_utt(); dec.process_raw((librosa.resample(seg, orig_sr=sr, target_sr=16000) * 32767).astype(np.int16).tobytes(), full_utt=True); dec.end_utt()
print(i, '->', dec.hyp().hypstr if dec.hyp() else None)
