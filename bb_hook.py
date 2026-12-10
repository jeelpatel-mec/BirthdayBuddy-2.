# Runs during "npm install" (package.json postinstall). It makes setup_android.py call bb_native_extra.py when it finishes,
# without replacing your setup_android.py. Safe to run many times; if anything looks odd it changes nothing.
import os, sys

here = os.path.dirname(os.path.abspath(__file__))
target = os.path.join(here, 'setup_android.py')
extra = os.path.join(here, 'bb_native_extra.py')
MARK = '# BB-EXTRA-HOOK'
HOOK = '''%s (added during npm install)
import atexit as _bbx_atexit, os as _bbx_os, runpy as _bbx_runpy
_bbx_dir = _bbx_os.path.dirname(_bbx_os.path.abspath(__file__))
def _bbx_run():
    try:
        _bbx_runpy.run_path(_bbx_os.path.join(_bbx_dir, 'bb_native_extra.py'), run_name='bb_extra')
    except BaseException as _e:
        print('[bb-extra] skipped:', _e)
_bbx_atexit.register(_bbx_run)
''' % MARK
try:
    if not (os.path.isfile(target) and os.path.isfile(extra)):
        print('[bb-hook] setup_android.py or bb_native_extra.py missing, nothing changed')
        sys.exit(0)
    s = open(target, encoding='utf-8').read()
    if MARK in s:
        print('[bb-hook] already hooked')
        sys.exit(0)
    lines = s.split('\n')
    i = 0
    while i < len(lines) and (lines[i].startswith('#') or not lines[i].strip() or lines[i].startswith('from __future__')):
        i += 1
    new = '\n'.join(lines[:i] + [HOOK.rstrip('\n')] + lines[i:])
    compile(new, 'setup_android.py', 'exec')
    open(target, 'w', encoding='utf-8', newline='\n').write(new)
    print('[bb-hook] setup_android.py will now also run bb_native_extra.py at the end')
except SystemExit:
    raise
except Exception as e:
    print('[bb-hook] nothing changed:', e)
