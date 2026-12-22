#!/usr/bin/env python3
"""Builds !DemoMod.big: adds $100,000 and $250,000 starting-cash choices to Skirmish.
Usage: python3 build.py [output.big]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
from modkit import ini, package

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '!DemoMod.big')
CASH = (100000, 250000)

choices = '\n\n'.join('MultiplayerStartingMoneyChoice\n  Value = %d\nEnd' % c for c in CASH)
package(HERE, OUT, {'Data/INI/Multiplayer.ini': ini('Multiplayer.ini').rstrip('\n') + '\n\n' + choices}, {})
