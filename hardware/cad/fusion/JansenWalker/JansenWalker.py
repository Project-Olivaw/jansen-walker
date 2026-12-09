"""Fusion script wrapper: Utilities > Add-Ins > Scripts and Add-Ins > + > pick this folder > Run.

Builds the Jansen walker in a new design with the modules one folder up.
"""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(context):
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import build_walker
    import importlib
    importlib.reload(build_walker)
    build_walker.HERE = HERE
    build_walker.run(context)
