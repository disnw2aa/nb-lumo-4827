# Speech to text (TinyASR), shared by all video skills
Main tool since 2027-01-02. Whisper (or the exact aligner in the long-form skill) stays as the automatic fallback.
- tiny_words.py: word times of a voice, and the known script on the heard words. Copies are in the skills; this is the newest
- ta-te-kn-ml.tzf.gz (Tamil model), silero_vad.onnx.gz (finds the voice), tinyasr_cli (program, Linux 64 bit), tinyasr_cli.c (its source)
From https://github.com/dkaraush/tinyasr, commit 82df8aaa266baacd80f54f80459028dd24e55b31, unchanged. Licence: LICENSE-tinyasr.txt (Apache 2.0); voice finder: Silero VAD (MIT).
tiny_words.py loads these files once into ~/.cache/tinyasr and checks them; if this storage cannot be reached it takes the models from the address above; without the program the old tool does the work.
