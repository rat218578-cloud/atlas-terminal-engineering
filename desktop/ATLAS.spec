# Build with: pyinstaller desktop/ATLAS.spec
from PyInstaller.utils.hooks import collect_all
from pathlib import Path
spec_path = Path(SPECPATH).resolve()
root = spec_path.parent if spec_path.is_file() else spec_path
if not (root / 'apps').exists() and (root.parent / 'apps').exists():
    root = root.parent
if not (root / 'apps' / 'web' / 'dist' / 'index.html').exists():
    raise RuntimeError('Frontend build not found at apps/web/dist; run npm build first.')
datas = [(str(root / 'apps' / 'web' / 'dist'), 'apps/web/dist')]
binaries = []
hiddenimports = ['app.providers.bcb_odata', 'uvicorn.logging', 'uvicorn.loops.auto', 'uvicorn.protocols.http.auto']
for package in ['webview', 'uvicorn', 'fastapi', 'pydantic', 'anyio', 'sniffio']:
    try:
        d, b, h = collect_all(package)
        datas += d; binaries += b; hiddenimports += h
    except Exception:
        pass
a = Analysis([str(root / 'desktop' / 'main.py')], pathex=[str(root / 'services' / 'api')], binaries=binaries, datas=datas, hiddenimports=hiddenimports, hookspath=[], hooksconfig={}, runtime_hooks=[], excludes=['tkinter'], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='ATLAS', debug=False, bootloader_ignore_signals=False, strip=False, upx=True, console=False)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=True, name='ATLAS')
