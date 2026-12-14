#!/usr/bin/env python3
# Тесты разработчика к выпуску v1.1 (в архив ученика не входят).
# Запуск: python3 testy/test_v1_1.py [папка агента]   (по умолчанию ../Агент-конструктор)
# 1) check_site ловит горизонтальную прокрутку как FAIL (на v1.0 этот тест падает: v1.0 давал PASS);
# 2) check_site не ругается на страницу без прокрутки;
# 3) snimki_sayta всегда печатает и сохраняет отчёт, без Traceback (на Windows был ConnectionResetError);
# 4) sloplint с исключениями агента: на чистой странице PASS, исключения названы;
# 5) нет сторонней библиотеки анимации и лицензий кроме MIT/Apache; все 16 живых блоков работают без библиотек.
# Код выхода: 0 — все прошли, 1 — есть провал, 3 — нет браузера (тесты 1–3 пропущены).
import os, sys, shutil, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
AGENT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "Агент-конструктор")
PY = sys.executable
FX = os.path.join(HERE, "fixtures")
LIB = os.path.join(FX, "biblioteka_onlayn")
env = dict(os.environ, PYTHONIOENCODING="utf-8")
sys.path.insert(0, os.path.join(AGENT, "tools"))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
fails = []
def run(cmd, timeout=400):
    r = subprocess.run(cmd, cwd=AGENT, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=timeout)
    return r.returncode, r.stdout, r.stderr
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "  " + info[-600:]))
    if not ok:
        fails.append(name)
def copy(name):
    d = os.path.join(tempfile.mkdtemp(prefix="t11_"), name)
    shutil.copytree(os.path.join(FX, name), d)
    return d
import snimki_sayta as S
if not S.find_browser():
    print("ПРОПУСК: браузер не найден, тесты 1–3 не запускались")
    browser = False
else:
    browser = True
if browser:
    d = copy("vbok")
    code, out, err = run([PY, "tools/check_site.py", d, LIB])
    check("1. check_site: страница шире экрана телефона = FAIL", code == 1 and "шире экрана" in out, out + err)
    d = copy("bez_vboka")
    code, out, err = run([PY, "tools/check_site.py", d, LIB])
    check("2. check_site: страница без прокрутки = PASS", code == 0 and "шире экрана" not in out and "горизонтальной прокрутки нет" in out, out + err)
    d = copy("vbok")
    code, out, err = run([PY, "tools/snimki_sayta.py", d, "--metka", "test"])
    zam = os.path.join(d, "_снимки", "test_zamery.md")
    check("3a. snimki_sayta: отчёт напечатан и сохранён", code == 0 and "# Снимки сайта" in out and os.path.isfile(zam), out + err)
    check("3b. snimki_sayta: без Traceback и ConnectionResetError", "Traceback" not in err + out and "ConnectionResetError" not in err + out, err)
    check("3c. snimki_sayta: ЕДЕТ ВБОК с названием элемента", "ЕДЕТ ВБОК" in out and "h1 (" in out, out)
node = shutil.which("node")
if node and subprocess.run([node, "--version"], capture_output=True).returncode == 0:
    d = copy("bez_vboka")
    code, out, err = run([node, "tools/sloplint_agenta.mjs", d])
    check("4a. sloplint_agenta: чистая страница = PASS, исключения названы", code == 0 and "Исключения" in out and "shtamp-20" in out, out + err)
    d = copy("vbok")
    code, out, err = run([node, "tools/sloplint_agenta.mjs", d])
    check("4b. sloplint_agenta: настоящие FAIL страницы не снимаются", code == 1 and "[34]" in out, out + err)
else:
    print("ПРОПУСК: Node не найден, тест 4 не запускался")
# 5a. в папке агента нет следов сторонней библиотеки анимации; код только под MIT/Apache, OFL 1.1 только для файлов шрифтов
import re as _re
bad_hits, lic_bad, lic_n, ofl_fam = [], [], 0, set()
font_fam = set()
for dp, dn, fn in os.walk(AGENT):
    dn[:] = [x for x in dn if x not in ("__pycache__", "_снимки")]
    for n in dn + fn:
        if _re.search(r"gsap|scrolltrigger|splittext|drawsvg", n, _re.I):
            bad_hits.append(os.path.relpath(os.path.join(dp, n), AGENT))
    for n in fn:
        pth = os.path.join(dp, n)
        if n.lower().endswith((".woff2", ".woff", ".ttf", ".otf")):
            font_fam.add(os.path.splitext(n)[0].lower().replace("_", "").replace("-", ""))
        if n.lower().endswith((".md", ".txt", ".html", ".css", ".js", ".mjs", ".py", ".json")):
            t = open(pth, encoding="utf-8", errors="ignore").read()
            if _re.search(r"gsap|scrolltrigger|splittext|drawsvg", t, _re.I):
                bad_hits.append(os.path.relpath(pth, AGENT))
        if _re.match(r"(?i)^(license|licence|copying|ofl)", n) or os.path.basename(dp) == "LICENSES":
            lic_n += 1
            t = open(pth, encoding="utf-8", errors="ignore").read()
            rel = os.path.relpath(pth, AGENT)
            if _re.search(r"GNU (Affero |Lesser )?General Public|No Charge|Webflow|Creative Commons", t):
                lic_bad.append(rel); continue
            if "SIL OPEN FONT LICENSE Version 1.1" in t:
                m = _re.match(r"OFL-1\.1-([A-Za-z]+)\.txt$", n)
                if os.path.basename(dp) != "LICENSES" or not m:
                    lic_bad.append(rel + " (OFL не для шрифта)")
                else:
                    ofl_fam.add(m.group(1).lower())
                continue
            if not ("MIT License" in t or "Permission is hereby granted, free of charge" in t or "Apache License" in t):
                lic_bad.append(rel)
for f in sorted(ofl_fam - font_fam):
    lic_bad.append("OFL-1.1-%s без файлов шрифта" % f)
for f in sorted(font_fam - ofl_fam):
    lic_bad.append("шрифт %s без текста OFL в LICENSES" % f)
check("5a. нет файлов и упоминаний сторонней библиотеки анимации; код только MIT/Apache, OFL 1.1 только у шрифтов (%d файлов, шрифтов %d)" % (lic_n, len(font_fam)), not bad_hits and not lic_bad and lic_n >= 2, "следы: %s; лицензии: %s" % (bad_hits[:6], lic_bad))
# 5b. все 16 живых блоков работают без библиотек: отрабатывают, сцена идёт по прокрутке, «уменьшить движение» = конечный вид
if browser:
    d = copy("vse_bloki")
    for f in ("zhivye-bloki.js", "zhivye-bloki.css"):
        shutil.copy(os.path.join(AGENT, "priemy", "zhivye_bloki", f), d)
    import json as _json, time as _time
    srv = p = prof = None
    try:
        srv = S.start_server(d); url = "http://127.0.0.1:%d/index.html" % srv.server_address[1]
        p, prof, port = S.launch(S.find_browser()); ws = S.WS(S.page_ws(port)); ws.call("Page.enable")
        def nav(reduce):
            ws.call("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 800, "deviceScaleFactor": 1, "mobile": False})
            ws.call("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "reduce" if reduce else "no-preference"}]})
            ws.call("Page.navigate", {"url": url}); _time.sleep(1.5)
        nav(False)
        S.evaluate(ws, "(function(){var e=document.querySelector('[data-zhivoy=process-scroll]');scrollTo(0,e.getBoundingClientRect().top+scrollY+(e.offsetHeight-innerHeight)*0.5);return 1})()"); _time.sleep(1.5)
        mid = S.evaluate(ws, "document.querySelectorAll('[data-zhivoy=process-scroll] [data-step].is-on').length")
        S.evaluate(ws, "(function(){scrollTo(0,document.querySelector('[data-zhivoy=cifry]').getBoundingClientRect().top+scrollY-innerHeight*0.4);return 1})()"); _time.sleep(1.8)
        res = _json.loads(S.evaluate(ws, "JSON.stringify({g:document.querySelectorAll('[data-zhivoy-gotov]').length,n:document.querySelectorAll('[data-zhivoy]').length,err:window.__errs||[],c:[].map.call(document.querySelectorAll('[data-zhivoy=cifry] [data-count]'),function(x){return x.textContent})})"))
        nav(True)
        red = _json.loads(S.evaluate(ws, "JSON.stringify({on:document.querySelectorAll('[data-zhivoy=process-scroll] [data-step].is-on').length,all:document.querySelectorAll('[data-zhivoy=process-scroll] [data-step]').length,tr:[].map.call(document.querySelectorAll('[data-zhivoy=shema-sborka] [data-uzel]'),function(n){return n.style.transform}).filter(function(t){return t&&t.indexOf('translate(0px, 0px)')<0}).length})"))
        info = "сцена на 50%%: %s этапа; блоки %s/%s; ошибки %s; цифры %s; reduce: %s" % (mid, res["g"], res["n"], res["err"], res["c"], red)
        check("5b. 16 живых блоков без библиотек: отработали, сцена по прокрутке, «уменьшить движение» = конечный вид", res["n"] == 16 and res["g"] == 16 and not res["err"] and mid == 2 and "с 2 012" in res["c"] and red["on"] == red["all"] and red["tr"] == 0, info)
        print("   " + info)
    except Exception as e:
        check("5b. 16 живых блоков без библиотек", False, repr(e))
    finally:
        try: S.stop(p, prof)
        except Exception: pass
        try: S.stop_server(srv)
        except Exception: pass
print("ИТОГ: " + ("PASS" if not fails else "FAIL (%d)" % len(fails)))
sys.exit(1 if fails else (0 if browser else 3))
