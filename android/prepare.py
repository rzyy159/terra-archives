"""Provision a project-local build kit from pinned, verified upstream archives (Windows x64)."""
from pathlib import Path
import hashlib
import shutil
import tempfile
import urllib.request
import zipfile

KIT = Path(__file__).resolve().parent / 'kit'
ARCHIVES = {
    'api': ('https://dl.google.com/android/repository/platform-35_r02.zip',
            '0988cacad01b38a18a47bac14a0695f246bc76c1b06c0eeb8eb0dc825ab0c8e0'),
    'build': ('https://dl.google.com/android/repository/build-tools_r35_windows.zip',
              '5753c679a1b90bcf6fbc9945a2ce39dfb9e74f1df0831a1e1866ae5b594326f0'),
    'java': ('https://corretto.aws/downloads/resources/17.0.21.1.2/amazon-corretto-17.0.21.1.2-windows-x64-jdk.zip',
             '2c8f079d861a42574718085186dccd0a15376dd6922f6abd395b4be436d780c2'),
}

def extract(kind, source, expected):
    with source.open('rb') as file:
        if hashlib.file_digest(file, 'sha256').hexdigest() != expected:
            raise RuntimeError('Invalid SHA256 for ' + source.name)
    with zipfile.ZipFile(source) as z:
        for item in z.infolist():
            if item.is_dir():
                continue
            rel = item.filename.split('/', 1)[1]
            if kind == 'java' and (rel.startswith(('jmods/', 'demo/', 'man/')) or rel.endswith('src.zip')):
                continue
            if kind == 'api' and rel not in {'android.jar', 'source.properties', 'NOTICE.txt', 'build.prop'}:
                continue
            if kind == 'build' and rel not in {
                'lib/apksigner.jar', 'lib/d8.jar', 'aapt2.exe', 'zipalign.exe', 'libwinpthread-1.dll', 'lib64/libwinpthread-1.dll',
                'source.properties', 'NOTICE.txt', 'dexdump.exe', 'core-lambda-stubs.jar'
            }:
                continue
            dest = KIT / kind / rel
            if not dest.resolve().is_relative_to(KIT.resolve()):
                raise ValueError('Invalid entry: ' + rel)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with z.open(item) as inp, dest.open('wb') as out:
                shutil.copyfileobj(inp, out)

def provision(kind, url, sha):
    print('Preparing', kind, flush=True)
    local = KIT / (kind + '.zip')
    if local.exists():
        extract(kind, local, sha)
        return
    with tempfile.TemporaryDirectory(dir=KIT) as folder:
        download = Path(folder) / (kind + '.zip')
        with urllib.request.urlopen(url, timeout=200) as stream, download.open('wb') as f:
            shutil.copyfileobj(stream, f)
        extract(kind, download, sha)

if __name__ == '__main__':
    KIT.mkdir(exist_ok=True)
    for name, pinned in ARCHIVES.items():
        provision(name, *pinned)
