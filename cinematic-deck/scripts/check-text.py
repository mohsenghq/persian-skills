#!/usr/bin/env python3
"""Check prose for characters the house style bans. Usage: check-text.py <file> [<file> ...]
Flags: em dash, arrow glyphs U+2190..U+21FF, hamza letters, Arabic yeh/kaf, and semicolons
inside quoted strings that contain Persian. Code syntax outside strings is ignored for ';'."""
import re
import sys

BAN = {'—': 'em dash', '؛': 'Persian semicolon', 'أ': 'alef with hamza', 'إ': 'alef with hamza below',
       'ؤ': 'waw with hamza', 'ئ': 'yeh with hamza', 'ي': 'Arabic yeh (use ی)', 'ك': 'Arabic kaf (use ک)'}
bad = 0
for f in sys.argv[1:]:
    for i, line in enumerate(open(f, encoding='utf-8'), 1):
        for ch, name in BAN.items():
            if ch in line:
                print(f'{f}:{i}: {name}'); bad += 1
        if re.search('[←-⇿]', line):
            print(f'{f}:{i}: arrow glyph'); bad += 1
        for s in re.findall(r"'([^'\\]*(?:\\.[^'\\]*)*)'", line):
            if ';' in s and re.search('[؀-ۿ]', s):
                print(f'{f}:{i}: semicolon in Persian text'); bad += 1
        if f.endswith('.md') and ';' in line and re.search('[؀-ۿ]', line):
            print(f'{f}:{i}: semicolon in Persian text'); bad += 1
print('banned characters:', bad)
sys.exit(1 if bad else 0)
