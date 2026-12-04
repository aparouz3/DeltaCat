#!/usr/bin/env python3
"""
A3 VoIP excision: iteratively delete files that import org.webrtc or
org.telegram.messenger.voip (and their dependents), protecting the seed files
the project actually vendors. Run from tgui/src/main/java with --apply,
without flags it only reports.
"""
import os
import re
import sys

ROOT = os.path.abspath('.')

SEED = {
    'org/telegram/ui/Cells/DialogCell.java',
    'org/telegram/ui/Cells/ChatMessageCell.java',
    'org/telegram/ui/Cells/BaseCell.java',
    'org/telegram/ui/Cells/IMessageCell.java',
    'org/telegram/ui/ActionBar/Theme.java',
    'org/telegram/ui/ActionBar/ThemeColors.java',
    'org/telegram/ui/ActionBar/ThemeDescription.java',
    'org/telegram/messenger/Emoji.java',
    'org/telegram/messenger/EmojiData.java',
}

BAD = re.compile(r'^import\s+(static\s+)?(org\.webrtc|org\.telegram\.messenger\.voip)\b', re.M)


def rel(p):
    return os.path.relpath(p, ROOT).replace('\\', '/')


def main():
    apply = '--apply' in sys.argv
    all_files = {}
    for dirpath, _, files in os.walk(ROOT):
        for f in files:
            if f.endswith('.java'):
                p = os.path.join(dirpath, f)
                all_files[rel(p)] = p

    # also nuke the voip package itself and the vendored fork remnants
    doomed = {rp for rp in all_files
              if rp.startswith('org/telegram/messenger/voip/')
              or rp.startswith('org/webrtc/')}

    rounds = 0
    while True:
        rounds += 1
        found = set()
        for rp, p in all_files.items():
            if rp in SEED or rp in doomed:
                continue
            try:
                with open(p, 'r', encoding='utf-8', errors='ignore') as fh:
                    src = fh.read(20000)  # imports are near the top
            except OSError:
                continue
            if BAD.search(src):
                found.add(rp)
        if not found:
            break
        doomed |= found
        print(f'round {rounds}: +{len(found)} (total {len(doomed)})')

    seed_hits = [rp for rp in SEED if rp in doomed]
    print(f'will delete {len(doomed)} files; seed collisions: {seed_hits or "none"}')
    if apply:
        for rp in sorted(doomed):
            if rp in all_files:
                os.remove(all_files[rp])
        print('applied')


if __name__ == '__main__':
    main()
