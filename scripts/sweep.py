"""The old name of hunt.py, kept so setups and habits from before the rename keep working. Runs hunt.py with the same arguments."""
import os
import runpy
import sys

sys.argv[0] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hunt.py")
sys.path.insert(0, os.path.dirname(sys.argv[0]))
runpy.run_path(sys.argv[0], run_name="__main__")
