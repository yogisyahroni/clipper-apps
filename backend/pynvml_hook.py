# Hook khusus untuk pynvml
try:
    import pynvml
    print(f"pynvml berhasil diimpor: {pynvml.__file__}")
except ImportError as e:
    print(f"pynvml gagal diimpor: {e}")
    # Jika gagal, kita tetap lanjutkan untuk keperluan PyInstaller
    pass