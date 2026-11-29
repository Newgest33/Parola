#!/usr/bin/env python3
"""Independent check of a voice-over or a finished video: what does a speech recogniser hear?

    python3 asr-check.py it assets/voice-it.wav [fr matijo-pros-fr.mp4 ...]

Uses Whisper small through sherpa-onnx (`pip install sherpa-onnx`), with the model folder
`sherpa-onnx-whisper-small/` next to this script or in $WHISPER_DIR (download and unpack
https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2).
Clips must be 30 s or shorter. A recogniser normalises spelling, so read the result for missing or
extra words and for how the brand name comes out, not as a letter-perfect transcript.
"""
import os, sys, subprocess, pathlib
import numpy as np, sherpa_onnx
D = pathlib.Path(os.environ.get('WHISPER_DIR', pathlib.Path(__file__).resolve().parent / 'sherpa-onnx-whisper-small'))
def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
a = sys.argv[1:]
for lang, f in zip(a[0::2], a[1::2]):
    r = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=str(D / 'small-encoder.int8.onnx'), decoder=str(D / 'small-decoder.int8.onnx'),
                                                   tokens=str(D / 'small-tokens.txt'), language=lang, task='transcribe', num_threads=4)
    x = load(f); s = r.create_stream(); s.accept_waveform(16000, x); r.decode_stream(s)
    print(f'[{lang}] {f} ({len(x) / 16000:.1f} s)\n    {s.result.text.strip()}\n')
