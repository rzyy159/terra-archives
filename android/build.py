"""Build and sign a fully offline Terra Archives reader from the neighbouring terra directory.

Requires the Windows JDK 17 + Android build-tools 35.0.0 extracted under android/kit.
Run 'python android/build.py --smoke' for a miniature packaging smoke test.
Run 'python android/build.py' to create the full APK next to terra/.
"""
import argparse
import hashlib
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import zipfile

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent
KIT = ROOT / 'kit'
JDK = KIT / 'java' / 'bin'
TOOLS = KIT / 'build'
JAR = KIT / 'api' / 'android.jar'
KEYS = ROOT / 'sign'
WORK = ROOT / 'work'
APK = ROOT.parent / '泰拉档案馆-典藏版.apk'

def run(*args, env=None):
    # Keep relative arguments when possible so native tools don't encounter Unicode paths.
    result = subprocess.run([str(a) for a in args], env=env, check=True, stdout=subprocess.PIPE)
    return result.stdout.decode('utf-8', 'replace').replace('\r\n', '\n')

def signing_env():
    KEYS.mkdir(exist_ok=True)
    secret = KEYS / 'password.txt'
    store = KEYS / 'archive.p12'
    if store.exists() != secret.exists():
        raise RuntimeError('Both signing files must be restored together. Check android/sign.')
    password = secret.read_text('ascii') if secret.exists() else secrets.token_urlsafe(32)
    env = dict(os.environ, ARCHIVE_PASS=password)
    if not store.exists():
        run(JDK / 'keytool.exe', '-genkeypair', '-alias', 'terra', '-keyalg', 'RSA', '-keysize', '3072',
            '-sigalg', 'SHA256withRSA', '-storetype', 'PKCS12', '-keystore', store,
            '-storepass:env', 'ARCHIVE_PASS', '-validity', '10950',
            '-dname', 'CN=Terra Archives Personal Reader', env=env)
        secret.write_text(password, encoding='ascii')
    return store, env

def build(smoke):
    WORK.mkdir(exist_ok=True)
    src = ROOT.parent / 'terra'
    if smoke:
        src = WORK / 'smoke'
        src.mkdir(exist_ok=True)
        (src / 'index.html').write_text('<!doctype html><meta charset="utf-8">泰拉档案馆 · 构建测试', encoding='utf-8')
    if not (src / 'index.html').is_file():
        raise FileNotFoundError('Missing '+str(src / 'index.html'))
    files = [f for f in sorted(src.rglob('*')) if f.is_file()
             and not any(p.startswith('.') for p in f.relative_to(src).parts)]
    for f in files:
        if not f.resolve().is_relative_to(src.resolve()):
            raise ValueError('Asset outside of the app folder: '+str(f))
    print('Packaging', len(files), 'assets,', sum(f.stat().st_size for f in files), 'bytes', flush=True)
    run(TOOLS / 'aapt2.exe', 'compile', '--dir', ROOT / 'res', '-o', 'resources.zip')
    run(TOOLS / 'aapt2.exe', 'link', '--manifest', ROOT / 'AndroidManifest.xml', '-I', JAR,
        '--min-sdk-version', 24, '--target-sdk-version', 35, '-o', 'base.apk', 'resources.zip')
    run(JDK / 'javac.exe', '-encoding', 'UTF-8', '--release', 8,
        '-classpath', JAR, '-d', 'classes', ROOT / 'Archive.java')
    run(JDK / 'java.exe', '-cp', TOOLS / 'lib' / 'd8.jar', 'com.android.tools.r8.D8',
        '--release', '--min-api', 24, '--lib', JAR, '--output', '.', *sorted(Path('classes').rglob('*.class')))
    with zipfile.ZipFile('base.apk', 'a') as out:
        out.write('classes.dex', 'classes.dex', compress_type=zipfile.ZIP_DEFLATED)
        for file in files:
            # Audio and images are already compressed. STORE lets Android seek directly to media offsets.
            mode = zipfile.ZIP_DEFLATED if file.suffix.lower() in {'.txt','.html','.svg','.js','.css','.json'} else zipfile.ZIP_STORED
            out.write(file, 'assets/'+file.relative_to(src).as_posix(), compress_type=mode, compresslevel=6)
    run(TOOLS / 'zipalign.exe', '-p', '4', 'base.apk', 'aligned.apk')
    store, env = signing_env()
    sign = [JDK / 'java.exe', '-jar', TOOLS / 'lib' / 'apksigner.jar']
    run(*sign, 'sign', '--ks', store, '--ks-key-alias', 'terra', '--ks-pass', 'env:ARCHIVE_PASS',
        '--v1-signing-enabled', 'true', '--v2-signing-enabled', 'true', '--v3-signing-enabled', 'true',
        '--v4-signing-enabled', 'false', '--out', 'signed.apk', 'aligned.apk', env=env)
    signature = run(*sign, 'verify', '--verbose', '--print-certs', 'signed.apk')
    print('\n'.join(s for s in signature.splitlines() if s.endswith(': true') or 'certificate SHA-256' in s))
    run(TOOLS / 'zipalign.exe', '-c', '4', 'signed.apk')
    badging = run(TOOLS / 'aapt2.exe', 'dump', 'badging', 'signed.apk')
    print('\n'.join(line for line in badging.splitlines() if line.startswith(
          ('package:', 'minSdkVersion:', 'targetSdkVersion:', 'application-label:', 'launchable-activity:', 'uses-permission:'))))
    if 'launchable-activity:' not in badging or 'uses-permission:' in badging:
        raise ValueError('Unexpected manifest entries')
    with zipfile.ZipFile('signed.apk') as apk:
        if apk.read('classes.dex') != Path('classes.dex').read_bytes():
            raise ValueError('Mismatch in classes.dex')
        names = {n for n in apk.namelist() if n.startswith('assets/')}
        if names != {'assets/'+file.relative_to(src).as_posix() for file in files}:
            raise ValueError('APK asset set differs from the input directory')
        for file in files:
            if apk.read('assets/'+file.relative_to(src).as_posix()) != file.read_bytes():
                raise ValueError('Asset mismatch: '+str(file))
    output = WORK / 'smoke.apk' if smoke else APK
    Path('signed.apk').replace(output)
    with output.open('rb') as f:
        print('SHA256:', hashlib.file_digest(f, 'sha256').hexdigest())
    print('OK:', output, output.stat().st_size, 'bytes')

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--smoke', action='store_true')
    opts = parser.parse_args()
    WORK.mkdir(exist_ok=True)
    previous = Path.cwd()
    with tempfile.TemporaryDirectory(prefix='pack-', dir=WORK) as folder:
        os.chdir(folder)
        try:
            build(opts.smoke)
        finally:
            os.chdir(previous)
