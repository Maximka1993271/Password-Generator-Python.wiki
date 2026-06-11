# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [('Icons/icon.ico', 'Icons'), ('Icons/app_icon.ico', 'Icons'), ('Icons/Shield_green.png', 'Icons'), ('Icons/Shield_red.png', 'Icons'), ('Icons/Shield_orange.png', 'Icons'), ('Icons/Shield_yellow.png', 'Icons'), ('Sounds/Mouse Click.mp3', 'Sounds'), ('Resources/DejaVuSans.ttf', 'Resources'), ('Resources/DejaVuSansCondensed.ttf', 'Resources'), ('Resources/DejaVuSansCondensed.pkl', 'Resources'), ('Resources/DejaVuSansCondensed.cw127.pkl', 'Resources'), ('Resources/diceware_words.json', 'Resources'), ('config.example.json', '.'), ('core', 'core'), ('gui', 'gui'), ('security', 'security'), ('storage', 'storage'), ('utils', 'utils'), ('Langs', 'Langs'), ('Icons', 'Icons'), ('Sounds', 'Sounds'), ('Resources', 'Resources')]
binaries = []
hiddenimports = ['customtkinter', 'tkinter', 'PIL._tkinter_finder', 'PIL.Image', 'PIL.ImageTk', 'PIL.ImageDraw', 'PIL.ImageFilter', 'PIL.ImageOps', 'argon2', 'argon2._ffi', 'argon2._legacy', 'fpdf', 'qrcode', 'qrcode.image.svg', 'qrcode.image.pil', 'cryptography', 'cryptography.hazmat.primitives.ciphers.aead', 'cryptography.hazmat.primitives.kdf.pbkdf2', 'cryptography.hazmat.primitives.kdf.scrypt', 'cryptography.hazmat.backends', 'cryptography.hazmat.backends.openssl', 'cryptography.hazmat.backends.openssl.aead', 'cryptography.exceptions', 'cryptography.hazmat.primitives.hashes', 'cryptography.hazmat.primitives.asymmetric.padding', 'cryptography.hazmat.primitives.asymmetric.rsa', 'cryptography.hazmat.primitives.asymmetric.utils', 'cryptography.hazmat.primitives.serialization', 'cryptography.hazmat.primitives.constant_time', 'cryptography.hazmat.primitives.keywrap', 'cryptography.hazmat.primitives.padding', 'cryptography.utils', 'sqlcipher3', 'sqlite3', 'psutil', 'requests', 'requests.auth', 'pykeepass', 'pykeepass.exceptions', 'pyperclip', 'defusedxml', 'defusedxml.ElementTree', 'ctypes', 'ctypes.wintypes', 'winshell', 'win32com.client', 'win32com', 'win32api', 'win32con', 'win32gui', 'win32process', 'webbrowser', 'secrets', 'hashlib', 'hmac', 'uuid', 'csv', 'html', 'html.parser', 'zipfile', 'binascii', 'dataclasses', 'enum', 'typing', 'pathlib', 'functools', 'weakref', 'gc', 'atexit', 'signal', 'datetime', 're', 'subprocess', 'threading', 'time', 'json', 'tempfile', 'shutil', 'platform', 'importlib', 'importlib.util', 'io', 'base64', 'zlib', 'bz2', 'lzma', 'socket', 'ssl', 'urllib', 'urllib.request', 'urllib.parse', 'urllib.error', 'http.client', 'email', 'email.mime.text', 'email.mime.multipart', 'email.mime.base', 'email.encoders', 'xml', 'xml.etree.ElementTree', 'xml.dom', 'xml.dom.minidom', 'queue', 'collections', 'collections.abc', 'abc', 'copy', 'copyreg', 'struct', 'array', 'math', 'random', 'string', 'logging', 'logging.handlers', 'traceback', 'inspect', 'pkgutil', 'pkg_resources', 'pkg_resources.extern']
tmp_ret = collect_all('customtkinter')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('qrcode')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('PIL')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('argon2')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('cryptography')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('fpdf')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('pykeepass')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('requests')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['Secure_Pass_Pro.pyw'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='SecurePassPro',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['Icons\\icon.ico'],
)
