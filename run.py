import sys
import os
import subprocess

base = os.path.dirname(os.path.abspath(__file__))
src_main = os.path.join(base, "src", "main.py")

if os.path.isfile(src_main):
    os.chdir(os.path.join(base, "src"))
    subprocess.run([sys.executable, "main.py"])
else:
    print("Error: src/main.py not found. Make sure you're in the pydlp-app folder.")
