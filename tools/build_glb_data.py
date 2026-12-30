# -*- coding: utf-8 -*-
"""Собирает models_data.js: все *.glb из корня репозитория в base64.

Нужен, чтобы 3D-просмотрщик (glb-viewer.js) открывался прямо с диска
(file://) без локального сервера: fetch() локальных файлов браузеры
блокируют, а <script src="models_data.js"> — нет.

Запуск:  python tools/build_glb_data.py
"""
import base64
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "models_data.js")


def main():
    names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "*.glb")))
    if not names:
        print("GLB-файлы не найдены", file=sys.stderr)
        return 1
    parts = []
    for name in names:
        with open(os.path.join(ROOT, name), "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        parts.append('  %s: "%s"' % (json.dumps(name), b64))
    text = ("/* Автогенерировано tools/build_glb_data.py — не редактировать вручную. */\n"
            "window.GLB_DATA = {\n" + ",\n".join(parts) + "\n};\n")
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("models_data.js: %d GLB, %.2f MB" % (len(names), os.path.getsize(OUT) / 1048576.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
