#!/usr/bin/env python3
"""Patches the generated Capacitor android project: icon, dark theme, widgets, plugin bridge, offline fonts.
Runs automatically after `npx cap sync` (see package.json). Safe to run many times."""
import os, re, sys, glob, json, shutil, subprocess, hashlib, urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
AND = os.path.join(ROOT, 'android')
if not os.path.isdir(os.path.join(AND, 'app', 'src', 'main')):
    print('[bb] android project not found yet, nothing to patch')
    sys.exit(0)
MAIN = os.path.join(AND, 'app', 'src', 'main')
RES = os.path.join(MAIN, 'res')
PKG = 'com.birthdaybuddy.app'
JAVA = os.path.join(MAIN, 'java', *PKG.split('.'))
BG = (13, 11, 26)
os.makedirs(JAVA, exist_ok=True)

def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)

# ---------------------------------------------------------------- reminder sound
# A soft four-note bell (about 2.5 s). Android plays it for the "bb2" notification channel (res/raw/bb_chime.ogg).
import base64
BB_CHIME_B64 = (
    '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'
    '0VRlW9I009REUVU1UVRVUTVt2VRV2/ZM05ZN19VtUVV1W7ZtYXht2/c907RtUVVt3XRdW3dt2fdlW9eNR9NMUxNFV9VEUXVNV9Vt'
    'U3VtXRNF1xVVV5ZF1ZVlV5Z1X5Vl3ddE0XVF1ZRdUXVlW5Vd33ZlWfdN1/V1VZaFX5Vl4bd1XRhu3zeeUVV1X5Vd31dl2Rdu3TZ+'
    '2/eFZ9I009RE0VU10VRd01V13XRd29ZE0XVFV7Vl0VRd2ZVt31dd2fY1UXRd0VVlWXRVWVZl2fddWfZ1UVV9W5Vl31dd2fdt3xeG'
    '2dZ94XRdXVdl2RdWWfZ929eV5dZ14fhM07ZN19V103V93/Z1Z5l1XfhF1/V9VZZ9Y7VlX/iF36n7xvGMqqrrqu0KvyrLwrALu/Pc'
    'vi+Uddv4bd1n3L6P8eP8xpFr28Ix67Zz3L6uLL/zM35lWHqmadum6/q66bq+L+u6Mdy+rxRV1ddVWzaG1ZWF4xZ+49h94ThG1/V9'
    'VZZ9Y7VlYdh933h+YXie17aN4fZ9ymzrRh98n/LMuo3t+8Zy+zrnd47O8AwJAAAYcAAACDChDBQasiIAiBMAYBByDjEFIVIMQggh'
    'pQ5CShFjEDLnpGTMSQmlpBZKSS1iDELmmJTMOSmhlJZCKS2FEloLpcQWSmmttVZrai3WEEproZQYQyktptZqTK3VGjEGIXNOSuac'
    'lFJKa6GU1jLnqHQOUuogpJRSarGkFGPlnJQMOiodhJRKKjGVlGIMqcRWUoq1pFRja7HlFmPOoZQWSyqxlZRibTHlGGPMOWIMQuac'
    'lMw5KaGU1kpJLVbOSekgpJQ5KKmkFGMpKcXMOUkdhJQ66CiVlGJMLcUWSomtpFRjKanFFmPOLcVYQ0ktlpRiLSnF2GLMucWWWweh'
    'tZBKjKGUGFuMObfWag2lxFhSirWkVGOMtfYYY86hlBhLKjWWlGJtNfbaYqw5tZZrarHmFmPPteXWa869p9ZqTbHl2mLMPeYYZM25'
    'Bw9Ca6GUFkMpMbbWam0x5hxKia2kVGMpKdYYY84t1tpDKTGWlGItKdUaY8w51thrai3XFmPPqcWaa87Bx5hjTy3WHGPMPcWWa825'
    '95pbkAUAAAw4AAAEmFAGCg1ZCQBEAQAQhCjFGIQGIcack9AgxJhzUirGnIOQSsWYcxBKypyDUEpKmXMQSkkplJJKSq2FUkpKqbUC'
    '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'
)
def write_chime():
    p = os.path.join(RES, 'raw', 'bb_chime.ogg')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    data = base64.b64decode(BB_CHIME_B64)
    if data[:4] != b'OggS' or len(data) < 5000:
        print('[bb] WARNING: reminder chime data looks wrong, skipping')
        return
    with open(p, 'wb') as f:
        f.write(data)
    print('[bb] reminder chime written (%d bytes)' % len(data))
write_chime()

# ---------------------------------------------------------------- icons
def ensure_pil():
    try:
        import PIL  # noqa
    except Exception:
        subprocess.call([sys.executable, '-m', 'pip', 'install', '--quiet', 'pillow'])
try:
    ensure_pil()
    from PIL import Image, ImageDraw

    def gift(S):
        k = 4
        W = S * k
        u = W / 100.0
        im = Image.new('RGBA', (W, W), (0, 0, 0, 0))
        grad = Image.new('RGBA', (W, W))
        gd = ImageDraw.Draw(grad)
        for y in range(W):
            t = y / float(W)
            gd.line([(0, y), (W, y)], fill=(int(124 + 131 * t), int(92 + 0 * t), int(255 - 117 * t), 255))
        mask = Image.new('L', (W, W), 0)
        md = ImageDraw.Draw(mask)
        md.rounded_rectangle((22 * u, 48 * u, 78 * u, 88 * u), radius=5 * u, fill=255)
        md.rounded_rectangle((16 * u, 34 * u, 84 * u, 50 * u), radius=5 * u, fill=255)
        im.paste(grad, (0, 0), mask)
        d = ImageDraw.Draw(im)
        gold = (255, 205, 70, 255)
        d.rectangle((46 * u, 34 * u, 54 * u, 88 * u), fill=gold)
        d.ellipse((30 * u, 17 * u, 50 * u, 36 * u), outline=gold, width=int(4 * u))
        d.ellipse((50 * u, 17 * u, 70 * u, 36 * u), outline=gold, width=int(4 * u))
        d.ellipse((45 * u, 27 * u, 55 * u, 37 * u), fill=gold)
        return im.resize((S, S), Image.LANCZOS)

    SRC = None
    try:
        SRC = Image.open(os.path.join(ROOT, 'icon_src.png')).convert('RGB')
    except Exception:
        SRC = None
    if SRC is not None:
        BG = (0, 0, 0)

    def legacy(S, round_=False):
        if SRC is not None:
            k = 4
            W = S * k
            mk = Image.new('L', (W, W), 0)
            dm = ImageDraw.Draw(mk)
            if round_:
                dm.ellipse((0, 0, W - 1, W - 1), fill=255)
            else:
                dm.rounded_rectangle((0, 0, W - 1, W - 1), radius=int(W * 0.22), fill=255)
            mk = mk.resize((S, S), Image.LANCZOS)
            im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
            im.paste(SRC.resize((S, S), Image.LANCZOS).convert('RGBA'), (0, 0), mk)
            return im
        k = 4
        W = S * k
        im = Image.new('RGBA', (W, W), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if round_:
            d.ellipse((0, 0, W - 1, W - 1), fill=BG + (255,))
        else:
            d.rounded_rectangle((0, 0, W - 1, W - 1), radius=int(W * 0.22), fill=BG + (255,))
        im = im.resize((S, S), Image.LANCZOS)
        g = gift(int(S * 0.64))
        im.alpha_composite(g, ((S - g.width) // 2, (S - g.height) // 2 + int(S * 0.02)))
        return im

    def foreground(S):
        if SRC is not None:
            im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
            c0 = int(SRC.width * 0.1)
            g = SRC.crop((c0, c0, SRC.width - c0, SRC.height - c0)).resize((int(S * 0.74), int(S * 0.74)), Image.LANCZOS).convert('RGBA')
            im.paste(g, ((S - g.width) // 2, (S - g.height) // 2))
            return im
        im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        g = gift(int(S * 0.5))
        im.alpha_composite(g, ((S - g.width) // 2, (S - g.height) // 2 + int(S * 0.01)))
        return im

    for dpi, s in (('mdpi', 48), ('hdpi', 72), ('xhdpi', 96), ('xxhdpi', 144), ('xxxhdpi', 192)):
        dd = os.path.join(RES, 'mipmap-' + dpi)
        os.makedirs(dd, exist_ok=True)
        legacy(s).save(os.path.join(dd, 'ic_launcher.png'))
        legacy(s, True).save(os.path.join(dd, 'ic_launcher_round.png'))
        foreground(int(s * 108 / 48)).save(os.path.join(dd, 'ic_launcher_foreground.png'))
    for f in glob.glob(os.path.join(RES, '**', 'splash.png'), recursive=True):
        try:
            sz = Image.open(f).size
            im = Image.new('RGBA', sz, BG + (255,))
            g = gift(int(min(sz) * 0.26)) if SRC is None else SRC.resize((int(min(sz) * 0.3),) * 2, Image.LANCZOS).convert('RGBA')
            im.alpha_composite(g, ((sz[0] - g.width) // 2, (sz[1] - g.height) // 2))
            im.convert('RGB').save(f)
        except Exception as e:
            print('[bb] splash skip', f, e)
    print('[bb] icons done')
except Exception as e:
    print('[bb] icon step failed (app will use default icon):', e)

w(os.path.join(RES, 'values', 'ic_launcher_background.xml'),
  '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n  <color name="ic_launcher_background">#000000</color>\n</resources>\n')
w(os.path.join(RES, 'values', 'bb_colors.xml'),
  '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n  <color name="bb_bg">#0D0B1A</color>\n</resources>\n')
adaptive = ('<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '  <background android:drawable="@color/ic_launcher_background"/>\n  <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n</adaptive-icon>\n')
w(os.path.join(RES, 'mipmap-anydpi-v26', 'ic_launcher.xml'), adaptive)
w(os.path.join(RES, 'mipmap-anydpi-v26', 'ic_launcher_round.xml'), adaptive)
w(os.path.join(RES, 'drawable', 'ic_stat_bb.xml'),
  '<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">\n'
  '  <path android:fillColor="#FFFFFFFF" android:pathData="M20,7h-2.2c0.1,-0.3 0.2,-0.6 0.2,-1 0,-1.7 -1.3,-3 -3,-3 -1,0 -1.9,0.5 -2.4,1.2L12,5.3l-0.6,-1.1C10.9,3.5 10,3 9,3 7.3,3 6,4.3 6,6c0,0.4 0.1,0.7 0.2,1H4C2.9,7 2,7.9 2,9v3h20V9C22,7.9 21.1,7 20,7zM9,5c0.6,0 1,0.4 1,1s-0.4,1 -1,1 -1,-0.4 -1,-1 0.4,-1 1,-1zM15,5c0.6,0 1,0.4 1,1s-0.4,1 -1,1 -1,-0.4 -1,-1 0.4,-1 1,-1zM3,14v6c0,1.1 0.9,2 2,2h6v-8H3zM13,14v8h6c1.1,0 2,-0.9 2,-2v-6H13z"/>\n</vector>\n')

# ---------------------------------------------------------------- dark theme
sp = os.path.join(RES, 'values', 'styles.xml')
if os.path.exists(sp):
    s = open(sp, encoding='utf-8').read()
    if 'bb-patched' not in s:
        items = ('\n        <item name="android:windowBackground">@color/bb_bg</item>\n        <item name="android:statusBarColor">@color/bb_bg</item>\n'
                 '        <item name="android:navigationBarColor">@color/bb_bg</item>\n        <item name="android:windowLightStatusBar">false</item>\n')
        s2 = re.sub(r'(<style name="AppTheme"[^>]*>)', lambda m: m.group(1) + items, s, count=1)
        if 'Theme.SplashScreen' in s:
            s2 = re.sub(r'(<style name="AppTheme\.NoActionBarLaunch"[^>]*>)', lambda m: m.group(1) + '\n        <item name="windowSplashScreenBackground">@color/bb_bg</item>', s2, count=1)
        s2 = s2.replace('</resources>', '    <!-- bb-patched -->\n</resources>')
        w(sp, s2)
        print('[bb] theme patched')

# ---------------------------------------------------------------- google sign-in: fixed app key + web client id
# 1) the same signing key on every build, so the SHA-1 registered in Google Cloud keeps matching
KS = os.path.join(ROOT, 'bb-debug.keystore')
try:
    if os.path.exists(KS):
        dd = os.path.join(os.path.expanduser('~'), '.android')
        os.makedirs(dd, exist_ok=True)
        shutil.copyfile(KS, os.path.join(dd, 'debug.keystore'))
        print('[bb] fixed signing key installed')
        try:
            kt = subprocess.run(['keytool', '-list', '-v', '-keystore', KS, '-storepass', 'android'], capture_output=True, text=True, timeout=40).stdout
            mm = re.search(r'SHA1:\s*([0-9A-Fa-f:]+)', kt)
            if mm:
                print('[bb] APP SHA-1 =', mm.group(1))
        except Exception as e:
            print('[bb] keytool skipped:', e)
    else:
        print('[bb] WARNING: bb-debug.keystore is missing, Google sign-in will not match')
except Exception as e:
    print('[bb] signing key copy failed:', e)
gp = os.path.join(AND, 'app', 'build.gradle')
try:
    if os.path.exists(gp) and os.path.exists(KS):
        g = open(gp, encoding='utf-8').read()
        if 'bb-signing' not in g:
            sc = ('\n    // bb-signing\n    signingConfigs {\n        bbdebug {\n            storeFile file("../../bb-debug.keystore")\n'
                  '            storePassword "android"\n            keyAlias "androiddebugkey"\n            keyPassword "android"\n        }\n    }\n')
            g2, n1 = re.subn(r'(\nandroid\s*\{)', lambda m_: m_.group(1) + sc, g, count=1)
            g3, n2 = re.subn(r'(\n\s*buildTypes\s*\{)', lambda m_: m_.group(1) + '\n        debug {\n            signingConfig signingConfigs.bbdebug\n        }', g2, count=1)
            if n1 and n2:
                w(gp, g3)
                print('[bb] gradle signing patched')
            else:
                print('[bb] gradle signing patch skipped (layout differs), using ~/.android key')
except Exception as e:
    print('[bb] gradle signing patch failed:', e)
# 2) web client id from google_client_id.txt (one line, ends with .apps.googleusercontent.com)
CID = ''
try:
    cp = os.path.join(ROOT, 'google_client_id.txt')
    if os.path.exists(cp):
        for ln in open(cp, encoding='utf-8-sig').read().splitlines():
            ln = ln.strip()
            if not ln or ln.startswith('#'):
                continue
            mc = re.search(r'([0-9]{6,}-[A-Za-z0-9_-]+\.apps\.googleusercontent\.com)', ln)
            if mc:
                CID = mc.group(1)
                break
except Exception as e:
    print('[bb] client id read failed:', e)
print('[bb] google client id:', (CID[:12] + '...' + CID[-28:]) if CID else 'NOT SET (sign-in will show a setup message)')
if not CID:
    print('[bb] ################################################################')
    print('[bb] WARNING: google_client_id.txt has no Web client ID. Google sign-in will NOT work.')
    print('[bb] Open google_client_id.txt, replace the PASTE line with your Web client ID, commit.')
    print('[bb] ################################################################')
# tell the app whether a client id is built in, so it can explain a missing setup instead of failing silently
try:
    pub = os.path.join(MAIN, 'assets', 'public', 'index.html')
    if os.path.exists(pub):
        hx = open(pub, encoding='utf-8').read()
        if '/*BB_GCID*/null' in hx:
            w(pub, hx.replace('/*BB_GCID*/null', '/*BB_GCID*/' + ('true' if CID else 'false'), 1))
            print('[bb] app told: web client id present =', bool(CID))
        else:
            print('[bb] BB_GCID marker not found in index.html (skipped)')
    else:
        print('[bb] public/index.html not found (skipped client id flag)')
except Exception as e:
    print('[bb] client id flag failed:', e)
stp = os.path.join(RES, 'values', 'strings.xml')
try:
    sx = open(stp, encoding='utf-8').read() if os.path.exists(stp) else '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n</resources>\n'
    sx = re.sub(r'\s*<string name="server_client_id">.*?</string>', '', sx, flags=re.S)
    sx = sx.replace('</resources>', '    <string name="server_client_id">' + (CID or 'NOT_SET') + '</string>\n</resources>', 1)
    w(stp, sx)
except Exception as e:
    print('[bb] strings.xml patch failed:', e)
try:
    for cfgp in (os.path.join(MAIN, 'assets', 'capacitor.config.json'),):
        if os.path.exists(cfgp):
            cfg = json.load(open(cfgp, encoding='utf-8'))
            ga = cfg.setdefault('plugins', {}).setdefault('GoogleAuth', {})
            ga['scopes'] = ['profile', 'email', 'https://www.googleapis.com/auth/drive.appdata']
            if CID:
                ga['serverClientId'] = CID
                ga['clientId'] = CID
            w(cfgp, json.dumps(cfg, indent=2))
            print('[bb] capacitor config: google auth set')
except Exception as e:
    print('[bb] capacitor config patch failed:', e)

# ---------------------------------------------------------------- manifest
mp = os.path.join(MAIN, 'AndroidManifest.xml')
m = open(mp, encoding='utf-8').read()
if 'bb-patched' not in m:
    perms = ''
    for pm in ('POST_NOTIFICATIONS', 'SCHEDULE_EXACT_ALARM', 'USE_EXACT_ALARM', 'RECEIVE_BOOT_COMPLETED', 'VIBRATE'):
        if 'android.permission.' + pm not in m:
            perms += '    <uses-permission android:name="android.permission.%s" />\n' % pm
    recv = ''
    for cls, label, res in (('CountdownWidget', 'BirthdayBuddy Next up', 'bb_widget_countdown'), ('NextThreeWidget', 'BirthdayBuddy Coming up', 'bb_widget_nextthree'),
                            ('MonthWidget', 'BirthdayBuddy Month', 'bb_widget_month'), ('ChartWidget', 'BirthdayBuddy Chart', 'bb_widget_chart'),
                            ('NoirWidget', 'BirthdayBuddy Noir', 'bb_widget_noir')):
        recv += ('        <receiver android:name=".%s" android:exported="true" android:label="%s">\n'
                 '            <intent-filter><action android:name="android.appwidget.action.APPWIDGET_UPDATE" /></intent-filter>\n'
                 '            <meta-data android:name="android.appwidget.provider" android:resource="@xml/%s" />\n        </receiver>\n') % (cls, label, res)
    m = m.replace('</application>', recv + '    </application>\n    <!-- bb-patched -->\n', 1)
    m = m.replace('</manifest>', perms + '</manifest>', 1)
    w(mp, m)
    print('[bb] manifest patched')

# ---------------------------------------------------------------- widget resources
w(os.path.join(RES, 'layout', 'bb_widget.xml'),
  '<?xml version="1.0" encoding="utf-8"?>\n<FrameLayout xmlns:android="http://schemas.android.com/apk/res/android" android:id="@+id/bb_root" android:layout_width="match_parent" android:layout_height="match_parent">\n'
  '    <ImageView android:id="@+id/bb_img" android:layout_width="match_parent" android:layout_height="match_parent" android:scaleType="fitXY" android:contentDescription="BirthdayBuddy widget" />\n</FrameLayout>\n')
def prov(name, wdp, hdp, cw, ch):
    w(os.path.join(RES, 'xml', name + '.xml'),
      '<?xml version="1.0" encoding="utf-8"?>\n<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"\n'
      '    android:minWidth="%ddp" android:minHeight="%ddp" android:targetCellWidth="%d" android:targetCellHeight="%d"\n'
      '    android:updatePeriodMillis="1800000" android:initialLayout="@layout/bb_widget" android:resizeMode="horizontal|vertical" android:widgetCategory="home_screen" />\n' % (wdp, hdp, cw, ch))
prov('bb_widget_countdown', 110, 110, 2, 2)
prov('bb_widget_nextthree', 250, 110, 4, 2)
prov('bb_widget_month', 250, 250, 4, 4)
prov('bb_widget_chart', 250, 110, 4, 2)
prov('bb_widget_noir', 110, 110, 2, 2)

# ---------------------------------------------------------------- java
J = {}
J['MainActivity'] = r'''package com.birthdaybuddy.app;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(WidgetBridgePlugin.class);
        super.onCreate(savedInstanceState);
    }
}
'''
J['WidgetBridgePlugin'] = r'''package com.birthdaybuddy.app;

import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

@CapacitorPlugin(name = "WidgetBridge")
public class WidgetBridgePlugin extends Plugin {
    @PluginMethod
    public void setData(PluginCall call) {
        String json = call.getString("json");
        Context ctx = getContext();
        if (json != null) {
            ctx.getSharedPreferences("bb", 0).edit().putString("data", json).apply();
        }
        refreshAll(ctx);
        call.resolve();
    }

    static void refreshAll(Context ctx) {
        try {
            AppWidgetManager mgr = AppWidgetManager.getInstance(ctx);
            refresh(ctx, mgr, new CountdownWidget());
            refresh(ctx, mgr, new NextThreeWidget());
            refresh(ctx, mgr, new MonthWidget());
            refresh(ctx, mgr, new ChartWidget());
            refresh(ctx, mgr, new NoirWidget());
        } catch (Throwable t) {
        }
    }

    private static void refresh(Context ctx, AppWidgetManager mgr, BBWidget w) {
        int[] ids = mgr.getAppWidgetIds(new ComponentName(ctx, w.getClass()));
        if (ids != null && ids.length > 0) {
            w.onUpdate(ctx, mgr, ids);
        }
    }
}
'''
J['BBData'] = r'''package com.birthdaybuddy.app;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.util.Base64;
import org.json.JSONArray;
import org.json.JSONObject;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;

public class BBData {
    public static class Person {
        public String id = "";
        public String name = "";
        public String type = "b";
        public int m, d, y, days, occYear;
        public Bitmap photo;
    }

    public int bg = 0xFF0D0B1A, a1 = 0xFF7C5CFF, a2 = 0xFFFF5C8A, a3 = 0xFF17C3B2, h1 = 0xFF5B3DF0, h2 = 0xFFB23BE3, h3 = 0xFFF0447E;
    public List<Person> people = new ArrayList<Person>();

    static int col(String s, int def) {
        try {
            return Color.parseColor(s.trim());
        } catch (Exception e) {
            return def;
        }
    }

    static boolean leap(int y) {
        return (y % 4 == 0 && y % 100 != 0) || y % 400 == 0;
    }

    public static Calendar today() {
        Calendar t = Calendar.getInstance();
        t.set(Calendar.HOUR_OF_DAY, 0);
        t.set(Calendar.MINUTE, 0);
        t.set(Calendar.SECOND, 0);
        t.set(Calendar.MILLISECOND, 0);
        return t;
    }

    public static BBData load(Context c) {
        BBData r = new BBData();
        String js = c.getSharedPreferences("bb", 0).getString("data", null);
        if (js == null) {
            return r;
        }
        try {
            JSONObject o = new JSONObject(js);
            JSONObject pal = o.optJSONObject("pal");
            if (pal != null) {
                r.bg = col(pal.optString("bg", "#0D0B1A"), r.bg);
                r.a1 = col(pal.optString("a1", "#7C5CFF"), r.a1);
                r.a2 = col(pal.optString("a2", "#FF5C8A"), r.a2);
                r.a3 = col(pal.optString("a3", "#17C3B2"), r.a3);
                r.h1 = col(pal.optString("h1", "#5B3DF0"), r.h1);
                r.h2 = col(pal.optString("h2", "#B23BE3"), r.h2);
                r.h3 = col(pal.optString("h3", "#F0447E"), r.h3);
            }
            JSONArray a = o.optJSONArray("people");
            if (a != null) {
                for (int i = 0; i < a.length(); i++) {
                    JSONObject j = a.optJSONObject(i);
                    if (j == null) {
                        continue;
                    }
                    Person p = new Person();
                    p.id = j.optString("id", "");
                    p.name = j.optString("n", "");
                    p.m = j.optInt("m", 1);
                    p.d = j.optInt("d", 1);
                    p.y = j.optInt("y", 0);
                    p.type = j.optString("t", "b");
                    String ph = j.optString("ph", "");
                    if (ph.length() > 20) {
                        try {
                            byte[] b = Base64.decode(ph, Base64.DEFAULT);
                            p.photo = BitmapFactory.decodeByteArray(b, 0, b.length);
                        } catch (Throwable t) {
                            p.photo = null;
                        }
                    }
                    r.people.add(p);
                }
            }
        } catch (Exception e) {
        }
        Calendar t = today();
        long todayMs = t.getTimeInMillis();
        int y0 = t.get(Calendar.YEAR);
        for (Person p : r.people) {
            for (int k = 0; k < 2; k++) {
                int yy = y0 + k;
                int dd = p.d;
                if (p.m == 2 && dd == 29 && !leap(yy)) {
                    dd = 28;
                }
                Calendar c2 = Calendar.getInstance();
                c2.clear();
                c2.set(yy, p.m - 1, dd);
                long ts = c2.getTimeInMillis();
                if (ts >= todayMs) {
                    p.days = (int) Math.round((ts - todayMs) / 86400000.0);
                    p.occYear = yy;
                    break;
                }
            }
        }
        Collections.sort(r.people, new Comparator<Person>() {
            @Override
            public int compare(Person x, Person y) {
                return x.days - y.days;
            }
        });
        return r;
    }
}
'''
J['BBDraw'] = r'''package com.birthdaybuddy.app;

import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.PorterDuff;
import android.graphics.PorterDuffXfermode;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Shader;
import android.graphics.Typeface;

public class BBDraw {
    static final String[] MON = {"Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"};
    static final String[] MFULL = {"January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"};

    static Paint paint() {
        Paint p = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
        return p;
    }

    static Paint text(int color, float size, boolean bold) {
        Paint p = paint();
        p.setColor(color);
        p.setTextSize(size);
        p.setTypeface(bold ? Typeface.create("sans-serif", Typeface.BOLD) : Typeface.create("sans-serif-medium", Typeface.NORMAL));
        p.setShadowLayer(size * 0.16f, 0f, size * 0.05f, 0x70000000);
        return p;
    }

    static int alpha(int c, int a) {
        return (c & 0x00FFFFFF) | (a << 24);
    }

    static int mix(int c1, int c2, float t) {
        int r = (int) (Color.red(c1) * (1 - t) + Color.red(c2) * t);
        int g = (int) (Color.green(c1) * (1 - t) + Color.green(c2) * t);
        int b = (int) (Color.blue(c1) * (1 - t) + Color.blue(c2) * t);
        return Color.argb(255, r, g, b);
    }

    static String fit(String s, Paint p, float maxW) {
        if (s == null) {
            return "";
        }
        if (p.measureText(s) <= maxW) {
            return s;
        }
        String t = s;
        while (t.length() > 1 && p.measureText(t + "…") > maxW) {
            t = t.substring(0, t.length() - 1);
        }
        return t + "…";
    }

    static String initials(String n) {
        String[] parts = n.trim().split("\\s+");
        String r = "";
        for (int i = 0; i < parts.length && i < 2; i++) {
            if (parts[i].length() > 0) {
                r += parts[i].substring(0, 1).toUpperCase();
            }
        }
        return r.length() > 0 ? r : "?";
    }

    static String dateText(BBData.Person p) {
        return p.d + " " + MON[Math.max(0, Math.min(11, p.m - 1))];
    }

    static String ordinal(int n) {
        int a = n % 100;
        if (a >= 11 && a <= 13) {
            return n + "th";
        }
        switch (n % 10) {
            case 1:
                return n + "st";
            case 2:
                return n + "nd";
            case 3:
                return n + "rd";
            default:
                return n + "th";
        }
    }

    static String sub(BBData.Person p) {
        String s = dateText(p);
        if (p.y > 0 && p.occYear - p.y > 0) {
            if ("a".equals(p.type)) {
                s += " · " + ordinal(p.occYear - p.y) + " anniversary";
            } else {
                s += " · turns " + (p.occYear - p.y);
            }
        }
        return s;
    }

    static String daysText(int d) {
        return d == 0 ? "Today" : d + "d";
    }

    static int begin(Canvas c, int w, int h) {
        return c.saveLayer(0f, 0f, (float) w, (float) h, null);
    }

    static void maskRound(Canvas c, int sc, float w, float h, float r) {
        Paint m = paint();
        m.setXfermode(new PorterDuffXfermode(PorterDuff.Mode.DST_IN));
        c.drawRoundRect(new RectF(0, 0, w, h), r, r, m);
        c.restoreToCount(sc);
        Paint st = paint();
        st.setStyle(Paint.Style.STROKE);
        float sw = Math.max(1.5f, w / 260f);
        st.setStrokeWidth(sw);
        st.setColor(0x2EFFFFFF);
        c.drawRoundRect(new RectF(sw / 2f, sw / 2f, w - sw / 2f, h - sw / 2f), r, r, st);
    }

    static void gradient(Canvas c, RectF r, int c1, int c2, boolean diagonal) {
        Paint p = paint();
        if (diagonal) {
            p.setShader(new LinearGradient(r.left, r.top, r.right, r.bottom, c1, c2, Shader.TileMode.CLAMP));
        } else {
            p.setShader(new LinearGradient(r.left, r.top, r.left, r.bottom, c1, c2, Shader.TileMode.CLAMP));
        }
        c.drawRect(r, p);
    }

    static void cover(Canvas c, Bitmap b, RectF dst, float fy) {
        if (b == null || b.getWidth() <= 0 || b.getHeight() <= 0) {
            return;
        }
        float s = Math.max(dst.width() / b.getWidth(), dst.height() / b.getHeight());
        float sw = dst.width() / s;
        float sh = dst.height() / s;
        float left = (b.getWidth() - sw) / 2f;
        float top = (b.getHeight() - sh) * fy;
        Rect src = new Rect(Math.round(left), Math.round(top), Math.round(left + sw), Math.round(top + sh));
        c.drawBitmap(b, src, dst, paint());
    }

    static void fallback(Canvas c, RectF r, BBData d, BBData.Person p, float dp) {
        gradient(c, r, d.h1, d.h3, true);
        Paint t = text(alpha(Color.WHITE, 70), Math.min(r.width(), r.height()) * 0.55f, true);
        t.setTextAlign(Paint.Align.CENTER);
        c.drawText(initials(p.name), r.centerX(), r.centerY() + t.getTextSize() * 0.35f, t);
    }

    static void pill(Canvas c, float right, float cy, String s, float size, int bg, int fg) {
        Paint t = text(fg, size, true);
        float tw = t.measureText(s);
        float padX = size * 0.7f;
        float ph = size * 1.9f;
        RectF r = new RectF(right - tw - padX * 2, cy - ph / 2f, right, cy + ph / 2f);
        Paint b = paint();
        b.setColor(bg);
        c.drawRoundRect(r, ph / 2f, ph / 2f, b);
        c.drawText(s, r.left + padX, cy + size * 0.35f, t);
    }
}
'''
J['BBWidget'] = r'''package com.birthdaybuddy.app;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.os.Bundle;
import android.widget.RemoteViews;

public abstract class BBWidget extends AppWidgetProvider {
    protected abstract void paint(Canvas c, int w, int h, BBData d, float dp);

    protected int defW() {
        return 160;
    }

    protected int defH() {
        return 160;
    }

    @Override
    public void onUpdate(Context ctx, AppWidgetManager m, int[] ids) {
        for (int id : ids) {
            render(ctx, m, id);
        }
    }

    @Override
    public void onAppWidgetOptionsChanged(Context ctx, AppWidgetManager m, int id, Bundle o) {
        render(ctx, m, id);
    }

    private void render(Context ctx, AppWidgetManager m, int id) {
        try {
            Bundle o = m.getAppWidgetOptions(id);
            float dens = ctx.getResources().getDisplayMetrics().density;
            int wd = o.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH, 0);
            int hd = o.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, 0);
            if (wd <= 0) {
                wd = defW();
            }
            if (hd <= 0) {
                hd = defH();
            }
            float w = wd * dens;
            float h = hd * dens;
            float scale = dens;
            android.util.DisplayMetrics dm = ctx.getResources().getDisplayMetrics();
            float budget = Math.min(2300000f, dm.widthPixels * (float) dm.heightPixels * 0.55f);
            float area = w * h;
            if (area > budget) {
                float k = (float) Math.sqrt(budget / area);
                w *= k;
                h *= k;
                scale = dens * k;
            }
            int iw = Math.max(60, Math.round(w));
            int ih = Math.max(60, Math.round(h));
            Bitmap b = Bitmap.createBitmap(iw, ih, Bitmap.Config.ARGB_8888);
            Canvas c = new Canvas(b);
            BBData d = BBData.load(ctx);
            paint(c, iw, ih, d, scale);
            RemoteViews rv = new RemoteViews(ctx.getPackageName(), R.layout.bb_widget);
            rv.setImageViewBitmap(R.id.bb_img, b);
            Intent in = new Intent(ctx, MainActivity.class);
            in.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
            PendingIntent pi = PendingIntent.getActivity(ctx, id, in, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
            rv.setOnClickPendingIntent(R.id.bb_root, pi);
            m.updateAppWidget(id, rv);
        } catch (Throwable t) {
        }
    }
}
'''
J['CountdownWidget'] = r'''package com.birthdaybuddy.app;

import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Shader;

public class CountdownWidget extends BBWidget {
    @Override
    protected void paint(Canvas c, int w, int h, BBData d, float dp) {
        int sc = BBDraw.begin(c, w, h);
        RectF box = new RectF(0, 0, w, h);
        if (d.people.isEmpty()) {
            BBDraw.gradient(c, box, d.h1, d.h3, true);
            Paint t = BBDraw.text(Color.WHITE, 15 * dp, true);
            t.setTextAlign(Paint.Align.CENTER);
            c.drawText("Add a birthday", w / 2f, h / 2f, t);
        } else {
            BBData.Person n = d.people.get(0);
            if (n.photo != null) {
                BBDraw.cover(c, n.photo, box, 0.3f);
            } else {
                BBDraw.fallback(c, box, d, n, dp);
            }
            Paint o = BBDraw.paint();
            o.setShader(new LinearGradient(0, h * 0.35f, 0, h, 0x00080614, 0xEB080614, Shader.TileMode.CLAMP));
            c.drawRect(box, o);
            BBDraw.pill(c, w - 10 * dp, 20 * dp, n.days == 0 ? "Today 🎉" : n.days + "d", 12 * dp, Color.WHITE, 0xFF2B1170);
            Paint s1 = BBDraw.text(Color.WHITE, 10 * dp, true);
            s1.setLetterSpacing(0.12f);
            s1.setAlpha(200);
            c.drawText("NEXT UP", 12 * dp, h - 52 * dp, s1);
            Paint nm = BBDraw.text(Color.WHITE, 17 * dp, true);
            c.drawText(BBDraw.fit(n.name, nm, w - 24 * dp), 12 * dp, h - 32 * dp, nm);
            Paint sb = BBDraw.text(Color.WHITE, 12 * dp, false);
            sb.setAlpha(225);
            c.drawText(BBDraw.fit(BBDraw.sub(n), sb, w - 24 * dp), 12 * dp, h - 14 * dp, sb);
        }
        BBDraw.maskRound(c, sc, w, h, 22 * dp);
    }
}
'''
J['NoirWidget'] = r'''package com.birthdaybuddy.app;

import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.ColorMatrix;
import android.graphics.ColorMatrixColorFilter;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RadialGradient;
import android.graphics.RectF;
import android.graphics.Shader;

public class NoirWidget extends BBWidget {
    private static Bitmap gray(Bitmap b) {
        Bitmap o = Bitmap.createBitmap(b.getWidth(), b.getHeight(), Bitmap.Config.ARGB_8888);
        Canvas cc = new Canvas(o);
        Paint p = new Paint(Paint.FILTER_BITMAP_FLAG);
        ColorMatrix m = new ColorMatrix();
        m.setSaturation(0f);
        p.setColorFilter(new ColorMatrixColorFilter(m));
        cc.drawBitmap(b, 0, 0, p);
        return o;
    }

    @Override
    protected void paint(Canvas c, int w, int h, BBData d, float dp) {
        int sc = BBDraw.begin(c, w, h);
        Paint bg = BBDraw.paint();
        bg.setColor(0xFF000000);
        c.drawRect(0, 0, w, h, bg);
        Paint gl = BBDraw.paint();
        gl.setShader(new RadialGradient(w * 0.5f, h * 0.42f, Math.max(w, h) * 0.75f, 0x2AFFFFFF, 0x00000000, Shader.TileMode.CLAMP));
        c.drawRect(0, 0, w, h, gl);
        if (d.people.isEmpty()) {
            Paint t = BBDraw.text(Color.WHITE, 14 * dp, true);
            t.setTextAlign(Paint.Align.CENTER);
            c.drawText("Add a birthday", w / 2f, h / 2f, t);
        } else {
            BBData.Person n = d.people.get(0);
            float cx = w / 2f;
            float cy = h * 0.42f;
            float r = Math.min(w, h * 0.9f) * 0.30f;
            RectF ring = new RectF(cx - r, cy - r, cx + r, cy + r);
            if (n.photo != null) {
                c.save();
                Path pa = new Path();
                pa.addCircle(cx, cy, r - 5 * dp, Path.Direction.CW);
                c.clipPath(pa);
                BBDraw.cover(c, gray(n.photo), ring, 0.3f);
                Paint dk = BBDraw.paint();
                dk.setColor(0xA6000000);
                c.drawRect(ring, dk);
                c.restore();
            }
            Paint tr = BBDraw.paint();
            tr.setStyle(Paint.Style.STROKE);
            tr.setStrokeWidth(2.5f * dp);
            tr.setColor(0x38FFFFFF);
            c.drawCircle(cx, cy, r, tr);
            float frac = Math.max(0f, Math.min(1f, 1f - n.days / 365f));
            Paint ar = BBDraw.paint();
            ar.setStyle(Paint.Style.STROKE);
            ar.setStrokeWidth(3.5f * dp);
            ar.setStrokeCap(Paint.Cap.ROUND);
            ar.setColor(Color.WHITE);
            c.drawArc(ring, -90f, 360f * frac, false, ar);
            Paint nt = BBDraw.text(Color.WHITE, (n.days == 0 ? 16 : 28) * dp, true);
            nt.setTextAlign(Paint.Align.CENTER);
            c.drawText(n.days == 0 ? "TODAY" : String.valueOf(n.days), cx, cy + (n.days == 0 ? 6 : 9) * dp, nt);
            if (n.days != 0) {
                Paint dl = BBDraw.text(0xB8FFFFFF, 8 * dp, true);
                dl.setLetterSpacing(0.25f);
                dl.setTextAlign(Paint.Align.CENTER);
                c.drawText(n.days == 1 ? "DAY" : "DAYS", cx, cy + 20 * dp, dl);
            }
            Paint nm = BBDraw.text(Color.WHITE, 12 * dp, true);
            nm.setLetterSpacing(0.08f);
            nm.setTextAlign(Paint.Align.CENTER);
            c.drawText(BBDraw.fit(n.name.toUpperCase(), nm, w - 20 * dp), cx, h - 24 * dp, nm);
            Paint sb = BBDraw.text(0x99FFFFFF, 10 * dp, false);
            sb.setTextAlign(Paint.Align.CENTER);
            c.drawText(BBDraw.fit(BBDraw.sub(n), sb, w - 20 * dp), cx, h - 9 * dp, sb);
        }
        BBDraw.maskRound(c, sc, w, h, 22 * dp);
    }
}
'''
J['NextThreeWidget'] = r'''package com.birthdaybuddy.app;

import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Shader;

public class NextThreeWidget extends BBWidget {
    @Override
    protected int defW() {
        return 250;
    }

    @Override
    protected int defH() {
        return 110;
    }

    @Override
    protected void paint(Canvas c, int w, int h, BBData d, float dp) {
        int sc = BBDraw.begin(c, w, h);
        Paint bgp = BBDraw.paint();
        bgp.setColor(BBDraw.mix(d.bg, Color.WHITE, 0.10f));
        c.drawRect(0, 0, w, h, bgp);
        Paint t = BBDraw.text(Color.WHITE, 10 * dp, true);
        t.setLetterSpacing(0.12f);
        t.setAlpha(190);
        c.drawText("COMING UP", 12 * dp, 20 * dp, t);
        if (d.people.isEmpty()) {
            Paint e = BBDraw.text(Color.WHITE, 13 * dp, false);
            e.setAlpha(200);
            c.drawText("Open BirthdayBuddy and add a birthday", 12 * dp, h / 2f + 8 * dp, e);
        } else {
            float top = 28 * dp;
            float gap = 5 * dp;
            int rows = Math.min(3, d.people.size());
            float rh = (h - top - 10 * dp - gap * (rows - 1)) / rows;
            rh = Math.min(rh, 52 * dp);
            for (int i = 0; i < rows; i++) {
                BBData.Person p = d.people.get(i);
                float y = top + i * (rh + gap);
                int rsc = c.saveLayer(0f, y, (float) w, y + rh, null);
                RectF row = new RectF(10 * dp, y, w - 10 * dp, y + rh);
                if (p.photo != null) {
                    BBDraw.cover(c, p.photo, row, 0.28f);
                } else {
                    BBDraw.fallback(c, row, d, p, dp);
                }
                Paint o = BBDraw.paint();
                o.setShader(new LinearGradient(row.left, 0, row.right, 0, 0xEB0A0818, 0x330A0818, Shader.TileMode.CLAMP));
                c.drawRect(row, o);
                Paint m = BBDraw.paint();
                m.setXfermode(new android.graphics.PorterDuffXfermode(android.graphics.PorterDuff.Mode.DST_IN));
                c.drawRoundRect(row, 14 * dp, 14 * dp, m);
                c.restoreToCount(rsc);
                Paint nm = BBDraw.text(Color.WHITE, 13 * dp, true);
                float pillW = 54 * dp;
                c.drawText(BBDraw.fit(p.name, nm, w - 20 * dp - pillW - 14 * dp), 20 * dp, y + rh * 0.45f, nm);
                Paint sb = BBDraw.text(Color.WHITE, 10.5f * dp, false);
                sb.setAlpha(210);
                c.drawText(BBDraw.fit(BBDraw.sub(p), sb, w - 20 * dp - pillW - 14 * dp), 20 * dp, y + rh * 0.45f + 13 * dp, sb);
                BBDraw.pill(c, w - 18 * dp, y + rh / 2f, BBDraw.daysText(p.days), 11 * dp, i == 0 ? d.a1 : 0x40FFFFFF, Color.WHITE);
            }
        }
        BBDraw.maskRound(c, sc, w, h, 22 * dp);
    }
}
'''
J['MonthWidget'] = r'''package com.birthdaybuddy.app;

import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.PorterDuff;
import android.graphics.PorterDuffXfermode;
import android.graphics.RectF;
import java.util.Calendar;

public class MonthWidget extends BBWidget {
    @Override
    protected int defW() {
        return 250;
    }

    @Override
    protected int defH() {
        return 250;
    }

    @Override
    protected void paint(Canvas c, int w, int h, BBData d, float dp) {
        int sc = BBDraw.begin(c, w, h);
        Paint bgp = BBDraw.paint();
        bgp.setColor(BBDraw.mix(d.bg, Color.WHITE, 0.10f));
        c.drawRect(0, 0, w, h, bgp);
        Calendar now = BBData.today();
        int year = now.get(Calendar.YEAR);
        int month = now.get(Calendar.MONTH);
        int today = now.get(Calendar.DAY_OF_MONTH);
        Paint hd = BBDraw.text(Color.WHITE, 15 * dp, true);
        c.drawText(BBDraw.MFULL[month] + " " + year, 14 * dp, 26 * dp, hd);
        float padX = 10 * dp;
        float cw = (w - padX * 2) / 7f;
        String[] wl = {"S", "M", "T", "W", "T", "F", "S"};
        Paint wp = BBDraw.text(0xAAFFFFFF, 10 * dp, true);
        wp.setTextAlign(Paint.Align.CENTER);
        float wy = 46 * dp;
        for (int i = 0; i < 7; i++) {
            c.drawText(wl[i], padX + cw * i + cw / 2f, wy, wp);
        }
        Calendar first = Calendar.getInstance();
        first.clear();
        first.set(year, month, 1);
        int off = first.get(Calendar.DAY_OF_WEEK) - 1;
        int dim = first.getActualMaximum(Calendar.DAY_OF_MONTH);
        int rows = (off + dim + 6) / 7;
        float gTop = 54 * dp;
        float ch = Math.min((h - gTop - 8 * dp) / rows, cw * 1.05f);
        Paint np = BBDraw.text(Color.WHITE, 12 * dp, false);
        np.setTextAlign(Paint.Align.CENTER);
        for (int day = 1; day <= dim; day++) {
            int idx = off + day - 1;
            float cx = padX + cw * (idx % 7) + cw / 2f;
            float cy = gTop + ch * (idx / 7) + ch / 2f;
            float rad = Math.min(cw, ch) / 2f - 1.5f * dp;
            BBData.Person ev = null;
            int cnt = 0;
            for (BBData.Person p : d.people) {
                boolean hit = p.m == month + 1 && (p.d == day || (p.m == 2 && p.d == 29 && day == 28 && !BBData.leap(year)));
                if (hit) {
                    cnt++;
                    if (ev == null || (ev.photo == null && p.photo != null)) {
                        ev = p;
                    }
                }
            }
            if (ev != null) {
                int lsc = c.saveLayer(cx - rad - 2, cy - rad - 2, cx + rad + 2, cy + rad + 2, null);
                RectF cr = new RectF(cx - rad, cy - rad, cx + rad, cy + rad);
                if (ev.photo != null) {
                    BBDraw.cover(c, ev.photo, cr, 0.28f);
                    Paint o = BBDraw.paint();
                    o.setColor(0x55000000);
                    c.drawRect(cr, o);
                } else {
                    BBDraw.gradient(c, cr, d.a1, d.a2, true);
                }
                Paint m = BBDraw.paint();
                m.setXfermode(new PorterDuffXfermode(PorterDuff.Mode.DST_IN));
                c.drawCircle(cx, cy, rad, m);
                c.restoreToCount(lsc);
                Paint bp = BBDraw.text(Color.WHITE, 12 * dp, true);
                bp.setTextAlign(Paint.Align.CENTER);
                c.drawText(String.valueOf(day), cx, cy + 4.2f * dp, bp);
            } else {
                c.drawText(String.valueOf(day), cx, cy + 4.2f * dp, np);
            }
            if (day == today) {
                Paint rp = BBDraw.paint();
                rp.setStyle(Paint.Style.STROKE);
                rp.setStrokeWidth(2 * dp);
                rp.setColor(0xFFFFD84A);
                c.drawCircle(cx, cy, rad, rp);
            }
        }
        BBDraw.maskRound(c, sc, w, h, 22 * dp);
    }
}
'''
J['ChartWidget'] = r'''package com.birthdaybuddy.app;

import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.RectF;
import java.util.Calendar;

public class ChartWidget extends BBWidget {
    @Override
    protected int defW() {
        return 250;
    }

    @Override
    protected int defH() {
        return 110;
    }

    @Override
    protected void paint(Canvas c, int w, int h, BBData d, float dp) {
        int sc = BBDraw.begin(c, w, h);
        Paint bgp = BBDraw.paint();
        bgp.setColor(BBDraw.mix(d.bg, Color.WHITE, 0.10f));
        c.drawRect(0, 0, w, h, bgp);
        Paint t = BBDraw.text(Color.WHITE, 10 * dp, true);
        t.setLetterSpacing(0.12f);
        t.setAlpha(190);
        c.drawText("BIRTHDAYS BY MONTH", 12 * dp, 20 * dp, t);
        Paint tot = BBDraw.text(Color.WHITE, 10 * dp, false);
        tot.setAlpha(190);
        tot.setTextAlign(Paint.Align.RIGHT);
        c.drawText(d.people.size() + " saved", w - 12 * dp, 20 * dp, tot);
        int[] cnt = new int[12];
        int mx = 1;
        for (BBData.Person p : d.people) {
            int mi = Math.max(0, Math.min(11, p.m - 1));
            cnt[mi]++;
            if (cnt[mi] > mx) {
                mx = cnt[mi];
            }
        }
        int cur = BBData.today().get(Calendar.MONTH);
        float padX = 12 * dp;
        float slot = (w - padX * 2) / 12f;
        float bw = slot * 0.62f;
        float baseY = h - 22 * dp;
        float topY = 32 * dp;
        String letters = "JFMAMJJASOND";
        Paint lp = BBDraw.text(0xAAFFFFFF, 9.5f * dp, false);
        lp.setTextAlign(Paint.Align.CENTER);
        for (int i = 0; i < 12; i++) {
            float cx = padX + slot * i + slot / 2f;
            float bh = Math.max(4 * dp, (baseY - topY) * cnt[i] / (float) mx);
            RectF r = new RectF(cx - bw / 2f, baseY - bh, cx + bw / 2f, baseY);
            Paint bp = BBDraw.paint();
            if (i == cur) {
                BBDraw.gradient(c, r, d.a2, d.a1, false);
            } else {
                bp.setColor(BBDraw.alpha(d.a1, 140));
                c.drawRoundRect(r, 3 * dp, 3 * dp, bp);
            }
            c.drawText(letters.substring(i, i + 1), cx, h - 7 * dp, lp);
        }
        BBDraw.maskRound(c, sc, w, h, 22 * dp);
    }
}
'''
for name, src in J.items():
    w(os.path.join(JAVA, name + '.java'), src)
print('[bb] java written')

# ---------------------------------------------------------------- background music (piano.mp3 sits next to index.html in the repo)
try:
    pubm = os.path.join(MAIN, 'assets', 'public')
    os.makedirs(pubm, exist_ok=True)
    found = glob.glob(os.path.join(ROOT, '*.mp3'))
    for f in found:
        shutil.copyfile(f, os.path.join(pubm, os.path.basename(f)))
        print('[bb] music file copied:', os.path.basename(f), os.path.getsize(f), 'bytes')
    if not found:
        print('[bb] no piano.mp3 in the repo root, background music will be off in this build')
except Exception as e:
    print('[bb] music copy failed:', e)

# ---------------------------------------------------------------- offline fonts (needs internet; falls back to online fonts)
try:
    pub = os.path.join(MAIN, 'assets', 'public')
    idx = os.path.join(pub, 'index.html')
    html = open(idx, encoding='utf-8').read()
    if 'bb-fonts-local' not in html:
        fam = ['Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700', 'Inter:wght@400;500;600', 'Playfair+Display:wght@700', 'Fredoka:wght@600', 'Nunito:wght@500;700', 'Unbounded:wght@600']
        url = 'https://fonts.googleapis.com/css2?' + '&'.join('family=' + f for f in fam) + '&display=swap'
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36'})
        css = urllib.request.urlopen(req, timeout=30).read().decode('utf-8')
        os.makedirs(os.path.join(pub, 'fonts'), exist_ok=True)
        blocks = re.findall(r'(/\*\s*([\w-]+)\s*\*/\s*@font-face\s*\{.*?\})', css, re.S)
        out = []
        for full, subset in blocks:
            if subset not in ('latin', 'latin-ext'):
                continue
            m2 = re.search(r'url\((https://[^)]+)\)', full)
            if not m2:
                continue
            u = m2.group(1)
            fn = hashlib.md5(u.encode()).hexdigest()[:12] + '.woff2'
            data = urllib.request.urlopen(u, timeout=30).read()
            open(os.path.join(pub, 'fonts', fn), 'wb').write(data)
            out.append(full.replace(u, 'fonts/' + fn))
        if out:
            html2 = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com[^>]*>', '<style id="bb-fonts-local">' + '\n'.join(out) + '</style>', html, count=1)
            html2 = html2.replace('function loadFont(id) {', 'function loadFont(id) { return;', 1)
            open(idx, 'w', encoding='utf-8').write(html2)
            print('[bb] fonts bundled:', len(out), 'files')
except Exception as e:
    print('[bb] offline fonts skipped:', e)
print('[bb] setup complete')
