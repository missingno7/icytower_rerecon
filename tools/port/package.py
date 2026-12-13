"""Stage Windows and Android candidates from the existing local release builds."""
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


ROOT = Path(__file__).resolve().parents[2]
WIN = ROOT / 'build/port/release'
ANDROID = ROOT / 'android/app/build/outputs/apk/release'


def check_apk(apk, version):
    info = json.loads((ANDROID / 'output-metadata.json').read_text(encoding='utf-8'))
    element, = info['elements']
    if (info['variantName'] != 'release' or element['versionName'] != version
            or element['outputFile'] != apk.name):
        raise SystemExit('Android release metadata disagrees with the Windows build')
    with ZipFile(apk) as z:
        if any(name.startswith('assets/') for name in z.namelist()):
            raise SystemExit('APK contains assets. Rebuild with --no-game-data')
        for abi in ('arm64-v8a', 'x86_64'):
            for lib in ('libmain.so', 'libSDL3.so'):
                z.getinfo(f'lib/{abi}/{lib}')
        if z.testzip():
            raise SystemExit('Corrupt Android package')


def main():
    cache = (WIN / 'CMakeCache.txt').read_text(encoding='utf-8')
    version = re.search(r'^CMAKE_PROJECT_VERSION:STATIC=([0-9.]+)$', cache, re.M).group(1)
    if 'CMAKE_BUILD_TYPE:STRING=Release\n' not in cache:
        raise SystemExit('Expected a Windows Release build')
    with (WIN / 'icytower.exe').open('rb') as binary:
        binary.seek(0x3c)
        binary.seek(int.from_bytes(binary.read(4), 'little'))
        if binary.read(6) != b'PE\x00\x00\x64\x86':
            raise SystemExit('Expected an x86-64 PE executable')
    apk = ANDROID / 'app-release.apk'
    check_apk(apk, version)
    out = ROOT / 'build/release' / ('v' + version)
    out.mkdir(parents=True, exist_ok=True)
    prefix = 'IcyTower-port-v' + version
    licenses = {
        'SDL3': WIN / '_deps/sdl3-src/LICENSE.txt',
        'allegro': ROOT / 'third_party/licenses/allegro-license.txt',
        'logg': ROOT / 'third_party/licenses/logg-license.txt',
        'libogg': ROOT / 'third_party/libogg-1.1.3/COPYING',
        'libvorbis': ROOT / 'third_party/libvorbis-1.2.0/COPYING',
    }
    with tempfile.TemporaryDirectory(dir=out) as temp:
        exe = Path(temp) / 'icytower-port.exe'
        subprocess.run(['strip', '-o', exe, WIN / 'icytower.exe'], check=True)
        name = prefix + '-windows-x64.zip'
        with ZipFile(Path(temp) / name, 'w', compression=ZIP_DEFLATED) as z:
            z.write(exe, exe.name)
            z.write(ROOT / 'packaging/README.txt', 'README.txt')
            for label, src in licenses.items():
                z.write(src, 'licenses/' + label + '.txt')
        (Path(temp) / name).replace(out / name)
    shutil.copyfile(apk, out / (prefix + '-android.apk'))
    shutil.copyfile(ROOT / 'packaging/NOTES.md', out / 'NOTES.md')
    print('Staged local packages in', out)


if __name__ == '__main__':
    main()
