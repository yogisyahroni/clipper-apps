import sys
try:
    from faster_whisper import WhisperModel
    print("faster_whisper berhasil diimpor")
    print("WhisperModel:", WhisperModel)
except ImportError as e:
    print(f"Error mengimpor faster_whisper: {e}")
    import traceback
    traceback.print_exc()