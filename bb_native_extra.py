# BirthdayBuddy extra native fixes. This file runs AFTER setup_android.py (see bb_hook.py) and only edits the files that
# setup_android.py has already generated. Every step is independent, idempotent and soft-fails: if something is not
# found it prints a line starting with "[bb-extra]" and the build simply carries on without that step.
import os, re, glob

ROOT = os.path.dirname(os.path.abspath(__file__))


def log(msg):
    print('[bb-extra] ' + msg)


def rd(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def wr(p, s):
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)


# 1) permissions needed so reminders can ring while the phone sleeps ---------------------------------------------------
try:
    mf = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
    if os.path.isfile(mf):
        s = rd(mf)
        add = ''
        for pm in ('WAKE_LOCK', 'REQUEST_IGNORE_BATTERY_OPTIMIZATIONS'):
            if 'android.permission.' + pm + '"' not in s:
                add += '    <uses-permission android:name="android.permission.%s" />\n' % pm
        if add and '<application' in s:
            s = s.replace('<application', add.lstrip(' ') + '    <application', 1)
            wr(mf, s)
            log('manifest: added ' + ', '.join(re.findall(r'permission\.(\w+)', add)))
        else:
            log('manifest: nothing to add')
    else:
        log('manifest not found, skipped')
except Exception as e:
    log('manifest step failed: %s' % e)

# 2) alarms must wake the phone (RTC -> RTC_WAKEUP in the local-notifications plugin) ---------------------------------
try:
    pat = os.path.join(ROOT, 'node_modules', '@capacitor', 'local-notifications', 'android', 'src', 'main', 'java', '**', '*.java')
    nfix = 0
    for fp in glob.glob(pat, recursive=True):
        src = rd(fp)
        if 'AlarmManager' not in src:
            continue
        new, n = re.subn(r'AlarmManager\.RTC(?!\w)', 'AlarmManager.RTC_WAKEUP', src)
        if n:
            wr(fp, new)
            nfix += n
            log('alarms now wake the phone (%d change%s in %s)' % (n, '' if n == 1 else 's', os.path.basename(fp)))
    if not nfix:
        log('alarm patch: nothing to change')
except Exception as e:
    log('alarm patch failed: %s' % e)

# 3) battery / settings helpers used by the Reminders screen --------------------------------------------------------
METHODS = {
    'batteryState': '''
    @PluginMethod
    public void batteryState(PluginCall call) {
        boolean ok = true;
        try {
            if (Build.VERSION.SDK_INT >= 23) {
                PowerManager pm = (PowerManager) getContext().getSystemService(Context.POWER_SERVICE);
                ok = pm != null && pm.isIgnoringBatteryOptimizations(getContext().getPackageName());
            }
        } catch (Throwable t) {
        }
        JSObject r = new JSObject();
        r.put("ignoring", ok);
        call.resolve(r);
    }
''',
    'bbLaunch': '''
    private void bbLaunch(Intent i) {
        Activity a = getActivity();
        if (a != null) {
            a.startActivity(i);
        } else {
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            getContext().startActivity(i);
        }
    }
''',
    'requestBattery': '''
    @PluginMethod
    public void requestBattery(PluginCall call) {
        boolean started = false;
        try {
            Intent i = new Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS);
            i.setData(Uri.parse("package:" + getContext().getPackageName()));
            bbLaunch(i);
            started = true;
        } catch (Throwable t) {
        }
        if (!started) {
            try {
                bbLaunch(new Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS));
            } catch (Throwable t) {
            }
        }
        call.resolve();
    }
''',
    'openAppSettings': '''
    @PluginMethod
    public void openAppSettings(PluginCall call) {
        try {
            Intent i = new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS);
            i.setData(Uri.fromParts("package", getContext().getPackageName(), null));
            bbLaunch(i);
            call.resolve();
        } catch (Throwable t) {
            call.reject("settings");
        }
    }
''',
}
IMPORTS = ['android.app.Activity', 'android.content.Context', 'android.content.Intent', 'android.net.Uri', 'android.os.Build',
           'android.os.PowerManager', 'android.provider.Settings', 'com.getcapacitor.JSObject', 'com.getcapacitor.PluginCall',
           'com.getcapacitor.PluginMethod']
try:
    hits = glob.glob(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', '**', 'WidgetBridgePlugin.java'), recursive=True)
    if not hits:
        log('WidgetBridgePlugin.java not found, battery helpers skipped')
    for fp in hits:
        s = rd(fp)
        add = ''
        for name in ('batteryState', 'bbLaunch', 'requestBattery', 'openAppSettings'):
            if not re.search(r'\b%s\s*\(' % name, s):
                add += METHODS[name]
        if not add:
            log('WidgetBridgePlugin: helpers already there')
            continue
        if 'bbLaunch' in add and 'class WidgetBridgePlugin' not in s:
            log('WidgetBridgePlugin: unexpected shape, skipped')
            continue
        end = s.rstrip().rfind('}')
        if end < 0:
            log('WidgetBridgePlugin: no closing brace, skipped')
            continue
        imp = ''
        for im in IMPORTS:
            if 'import %s;' % im not in s:
                imp += 'import %s;\n' % im
        m = re.search(r'^package\s+[\w.]+;\s*\n', s, re.M)
        if not m:
            log('WidgetBridgePlugin: no package line, skipped')
            continue
        s2 = s[:end] + add + s[end:]
        s2 = s2[:m.end()] + '\n' + imp + s2[m.end():]
        wr(fp, s2)
        log('WidgetBridgePlugin: added ' + ', '.join(n for n in ('batteryState', 'requestBattery', 'openAppSettings') if METHODS[n] in add))
except Exception as e:
    log('battery helpers failed: %s' % e)
