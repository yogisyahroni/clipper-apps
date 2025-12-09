#!/usr/bin/env python3
"""
Skrip untuk menginstal FFmpeg ke dalam proyek ClipperPro Desktop
"""
import os
import sys
import platform
import subprocess
import urllib.request
import zipfile
import tarfile
from pathlib import Path


def get_system_info():
    """Mendapatkan informasi sistem operasi"""
    system = platform.system().lower()
    arch = platform.machine().lower()
    
    return system, arch


def download_file(url, destination):
    """Mengunduh file dari URL"""
    print(f"Mengunduh {url} ke {destination}")
    urllib.request.urlretrieve(url, destination)
    print("Unduhan selesai")


def extract_archive(archive_path, extract_to):
    """Mengekstrak file arsip"""
    print(f"Mengekstrak {archive_path} ke {extract_to}")
    
    if archive_path.endswith('.zip'):
        with zipfile.ZipFile(archive_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
    elif archive_path.endswith(('.tar.gz', '.tgz')):
        with tarfile.open(archive_path, 'r:gz') as tar_ref:
            tar_ref.extractall(extract_to)
    
    print("Ekstraksi selesai")


def install_ffmpeg_windows():
    """Instalasi FFmpeg untuk Windows"""
    print("Menginstal FFmpeg untuk Windows...")
    
    # URL untuk FFmpeg Windows (ganti dengan URL terbaru jika perlu)
    url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-git-full.zip"
    
    # Buat direktori sementara
    temp_dir = Path("temp")
    temp_dir.mkdir(exist_ok=True)
    
    # Unduh FFmpeg
    ffmpeg_zip = temp_dir / "ffmpeg.zip"
    download_file(url, ffmpeg_zip)
    
    # Ekstrak FFmpeg
    ffmpeg_dir = temp_dir / "ffmpeg"
    extract_archive(str(ffmpeg_zip), str(ffmpeg_dir))
    
    # Cari direktori bin
    bin_dirs = list(ffmpeg_dir.glob("ffmpeg-*-full_build/bin"))
    if not bin_dirs:
        print("Tidak dapat menemukan direktori bin dalam arsip FFmpeg")
        return False
    
    # Salin file ke direktori proyek
    project_bin_dir = Path("bin")
    project_bin_dir.mkdir(exist_ok=True)
    
    bin_dir = bin_dirs[0]
    for file in bin_dir.glob("*"):
        if file.suffix in ['.exe', '.dll']:
            dest = project_bin_dir / file.name
            dest.write_bytes(file.read_bytes())
            print(f"Menyalin {file.name} ke {project_bin_dir}")
    
    # Hapus file sementara
    import shutil
    shutil.rmtree(temp_dir)
    
    print("Instalasi FFmpeg untuk Windows selesai")
    return True


def install_ffmpeg_macos():
    """Instalasi FFmpeg untuk macOS"""
    print("Menginstal FFmpeg untuk macOS...")
    
    try:
        # Cek apakah Homebrew terinstal
        subprocess.run(['brew', '--version'], check=True, stdout=subprocess.DEVNULL)
        
        # Instal FFmpeg menggunakan Homebrew
        subprocess.run(['brew', 'install', 'ffmpeg'], check=True)
        print("Instalasi FFmpeg untuk macOS selesai")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Homebrew tidak ditemukan atau gagal menginstal FFmpeg")
        print("Silakan instal Homebrew terlebih dahulu atau instal FFmpeg secara manual")
        return False


def install_ffmpeg_linux():
    """Instalasi FFmpeg untuk Linux"""
    print("Menginstal FFmpeg untuk Linux...")
    
    try:
        # Coba instal menggunakan apt (Ubuntu/Debian)
        subprocess.run(['apt', 'list', 'ffmpeg'], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(['sudo', 'apt', 'update'], check=True)
        subprocess.run(['sudo', 'apt', 'install', '-y', 'ffmpeg'], check=True)
        print("Instalasi FFmpeg untuk Linux selesai")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        try:
            # Coba instal menggunakan yum (CentOS/RHEL)
            subprocess.run(['yum', 'list', 'ffmpeg'], check=True, stdout=subprocess.DEVNULL)
            subprocess.run(['sudo', 'yum', 'install', '-y', 'ffmpeg'], check=True)
            print("Instalasi FFmpeg untuk Linux selesai")
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            try:
                # Coba instal menggunakan dnf (Fedora)
                subprocess.run(['dnf', 'list', 'ffmpeg'], check=True, stdout=subprocess.DEVNULL)
                subprocess.run(['sudo', 'dnf', 'install', '-y', 'ffmpeg'], check=True)
                print("Instalasi FFmpeg untuk Linux selesai")
                return True
            except (subprocess.CalledProcessError, FileNotFoundError):
                print("Tidak dapat menginstal FFmpeg secara otomatis")
                print("Silakan instal FFmpeg secara manual atau gunakan paket manajer sistem Anda")
                return False


def main():
    """Fungsi utama skrip instalasi"""
    print("Mulai instalasi FFmpeg untuk ClipperPro Desktop")
    
    system, arch = get_system_info()
    print(f"Sistem terdeteksi: {system} {arch}")
    
    success = False
    
    if system == "windows":
        success = install_ffmpeg_windows()
    elif system == "darwin":  # macOS
        success = install_ffmpeg_macos()
    elif system == "linux":
        success = install_ffmpeg_linux()
    else:
        print(f"Sistem operasi {system} tidak didukung secara otomatis")
        print("Silakan instal FFmpeg secara manual")
    
    if success:
        print("\nInstalasi FFmpeg berhasil!")
        print("FFmpeg sekarang siap digunakan dalam proyek ClipperPro Desktop")
    else:
        print("\nInstalasi FFmpeg gagal!")
        print("Silakan instal FFmpeg secara manual dan pastikan ada di PATH")
        sys.exit(1)


if __name__ == "__main__":
    main()