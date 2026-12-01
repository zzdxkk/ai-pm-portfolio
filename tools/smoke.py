# -*- coding: utf-8 -*-
"""一键自检：跑三套原型的程序与单元测试，并核对报告产物。"""
import os
import subprocess
import sys
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPS = ["rag-local-qa", "geo-eval", "agent-orchestration"]


def run_main(app):
    path = os.path.join(BASE, app, "app", "main.py")
    r = subprocess.run([sys.executable, path], capture_output=True, text=True, cwd=BASE)
    if r.returncode != 0:
        print(f"[FAIL] {app} main.py 退出码 {r.returncode}")
        print(r.stderr)
        return False
    print(f"[OK] {app} main.py: {r.stdout.strip()}")
    return True


def run_tests(app):
    suite = unittest.defaultTestLoader.discover(os.path.join(BASE, app, "tests"))
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    return result.wasSuccessful()


def main():
    ok = True
    for app in APPS:
        ok = run_main(app) and ok
        ok = run_tests(app) and ok

    expected_reports = [
        os.path.join(BASE, "rag-local-qa", "out", "report.md"),
        os.path.join(BASE, "geo-eval", "out", "geo_report.md"),
        os.path.join(BASE, "agent-orchestration", "out", "orchestration_report.md"),
    ]
    for path in expected_reports:
        if os.path.exists(path) and os.path.getsize(path) > 0:
            print(f"[OK] 报告产物 {os.path.relpath(path, BASE)}")
        else:
            print(f"[FAIL] 缺少报告产物 {path}")
            ok = False

    print("\n全部通过 ✅" if ok else "\n存在失败 ❌")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
