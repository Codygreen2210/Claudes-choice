#!/usr/bin/env python3
"""The narrator, taking acting notes in plain words (Dec 31 2026). Cody's pick: "qwen_our_narrator_2".

Free, runs on the CPU, no credits (Qwen3-TTS, Apache 2.0). It is our same narrator (Kokoro Fenrir/Puck, Santa prank read):
narrator_qwen.npy is his voice print, put in place of the stock speaker "ryan" in the CustomVoice model, because the
official voice-copying model does not take directions.

Setup, once per machine (needs huggingface.co and *.hf.co allowed; about 4.5 GB):
    python3 -m venv ~/qwen/env && ~/qwen/env/bin/pip install qwen-tts soundfile
    bash studio/voice/qwen_setup.sh
Use:
    ~/qwen/env/bin/python studio/voice/qwen_read.py script.txt OUTDIR --notes "Calm at first. ..." --takes 4
Makes OUTDIR/take1.wav ... (24 kHz mono). About 5-6 s of work per second of speech on 2 cores, plus loading.
"""
import argparse, os, time, numpy as np, torch, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
# the notes behind the take Cody picked; write new ones for each script
NOTES = ("Tell it as one flowing story. The first sentence is calm and easygoing. The second sentence is faster and louder, "
         "urgent and shocked. The last sentence is lower, slow, heavy and dead serious. Never whisper.")

def load(model):
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count() or 2)
    m = Qwen3TTSModel.from_pretrained(model, device_map="cpu", dtype=torch.bfloat16, attn_implementation="sdpa")
    w = m.model.talker.get_input_embeddings().weight.data
    w[m.model.config.talker_config.spk_id["ryan"]] = torch.from_numpy(np.load(os.path.join(HERE, "narrator_qwen.npy"))).to(w.dtype)
    return m

def read(m, text, notes, seed):
    torch.manual_seed(seed)
    w, sr = m.generate_custom_voice(text=text, language="English", speaker="ryan", instruct=notes,
                                    non_streaming_mode=True, max_new_tokens=int(len(text.split()) * 9 + 120))
    return w[0], sr

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("out"); ap.add_argument("--notes", default=NOTES)
    ap.add_argument("--takes", type=int, default=4); ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--model", default=os.path.expanduser("~/qwen/cv"))
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    text = " ".join(open(a.script).read().split()); m = load(a.model)
    for i in range(a.seed, a.seed + a.takes):
        t = time.time(); y, sr = read(m, text, a.notes, i); sf.write(f"{a.out}/take{i}.wav", y, sr)
        print(f"take{i} {len(y)/sr:.1f}s made in {time.time()-t:.0f}s", flush=True)
