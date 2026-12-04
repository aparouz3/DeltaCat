#!/usr/bin/env python3
"""
A3 surgery: reduce the vendored tree to the chat-rendering closure.

Algorithm:
  1. Seed = the files this plan exists to vendor (DialogCell, ChatMessageCell,
     BaseCell, IMessageCell, Theme, ThemeColors, ThemeDescription, Emoji,
     EmojiData) -- these are never deleted.
  2. Delete every out-of-scope package outright.
  3. Fixpoint: delete any non-seed file whose imports reference a class that no
     longer exists. Repeat until stable.
  4. Report what the seed files still need that was deleted, so stubs can be
     written for exactly that surface.

Run from tgui/src/main/java.
"""
import os
import re
import sys

ROOT = os.path.abspath('.')
JAVA = os.path.join(ROOT, 'org')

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

OUT_OF_SCOPE = [
    'org/telegram/ui/Stories',
    'org/telegram/ui/Stars',
    'org/telegram/ui/Wallet',
    'org/telegram/ui/iv',
    'org/telegram/ui/web',
    'org/telegram/ui/bots',
    'org/telegram/ui/Business',
    'org/telegram/ui/Components/voip',
    'org/telegram/messenger/voip',
    'org/telegram/ui/Components/Paint',
    'org/telegram/ui/Components/Premium',
]

IMPORT_RE = re.compile(r'^import\s+(static\s+)?([\w.]+)\s*;', re.M)


def rel(path):
    return os.path.relpath(path, ROOT).replace('\\', '/')


def is_out_of_scope(relpath):
    return any(relpath.startswith(p + '/') for p in OUT_OF_SCOPE)


def collect_java():
    out = {}
    for dirpath, _, files in os.walk(ROOT):
        for f in files:
            if f.endswith('.java'):
                p = os.path.join(dirpath, f)
                out[rel(p)] = p
    return out


def imports_of(path):
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
            src = fh.read()
    except OSError:
        return []
    result = []
    for m in IMPORT_RE.finditer(src):
        name = m.group(2)
        if name.startswith('org.telegram.'):
            result.append(name)
    return result


def class_exists(fqn, present):
    """fqn -> does some present file define it (outer class)?"""
    path = fqn.replace('.', '/') + '.java'
    return path in present


def main():
    dry = '--apply' not in sys.argv
    files = collect_java()
    print(f'before: {len(files)} java files')

    # Step 2: delete out-of-scope packages.
    deleted = set()
    for rp in list(files):
        if is_out_of_scope(rp) and rp not in SEED:
            if not dry:
                os.remove(files[rp])
            deleted.add(rp)
            del files[rp]
    print(f'after deleting out-of-scope packages: {len(files)} '
          f'(removed {len(deleted)})')

    # Step 3: fixpoint deletion of non-seed files referencing missing classes.
    rounds = 0
    while True:
        rounds += 1
        present = set(files.keys())
        to_delete = []
        for rp, p in files.items():
            if rp in SEED:
                continue
            missing = [i for i in imports_of(p) if not class_exists(i, present)]
            if missing:
                to_delete.append(rp)
        if not to_delete:
            break
        for rp in to_delete:
            if not dry:
                os.remove(files[rp])
            deleted.add(rp)
            del files[rp]
        print(f'  round {rounds}: deleted {len(to_delete)} more')

    print(f'final: {len(files)} java files, {rounds} cascade rounds')

    # Step 4: what do the seed files need that is gone?
    present = set(files.keys())
    needed = {}
    for seed in SEED:
        p = os.path.join(ROOT, seed)
        if not os.path.exists(p):
            print(f'!! seed missing: {seed}')
            continue
        for i in imports_of(p):
            if not class_exists(i, present):
                needed.setdefault(i, []).append(seed)
    print(f'\nseed files need {len(needed)} stubbed classes:')
    for k in sorted(needed):
        print(f'  {k}   <- {", ".join(sorted(needed[k]))}')

    if not dry:
        with open(os.path.join(ROOT, '_deleted.txt'), 'w', encoding='utf-8') as fh:
            for d in sorted(deleted):
                fh.write(d + '\n')
        print(f'\nwrote _deleted.txt ({len(deleted)} entries)')


if __name__ == '__main__':
    main()
