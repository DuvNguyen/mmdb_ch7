# main.py

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from gui.app import run


def main():
    print("=" * 55)
    print("  RS-Tree Video Database")
    print("  INT1418 – Multimedia Database Systems")
    print("=" * 55)
    run()


if __name__ == "__main__":
    main()