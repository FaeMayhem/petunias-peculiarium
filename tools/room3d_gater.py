"""gater: see tools/room3d_outdoor.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d_outdoor import *              # noqa
if __name__ == '__main__': main('gater', lambda: build_gate('college'))
