serve:
    python3 -m http.server 8123
setup:
    pip install numpy scipy scikit-image fast-simplification opencv-python-headless cairocffi playwright && playwright install chromium
models:
    cd tools && python3 build.py
moves repo:
    cd tools && python3 mocap.py {{repo}}
site:
    python3 tools/site.py
test:
    python3 test/play.py man wolf
    python3 test/save.py
    python3 test/god.py
    python3 test/map.py
    python3 test/offline.py
