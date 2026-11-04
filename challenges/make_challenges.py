"""Make the starter and each challenge's completed main.py from challenges/solution.py.

In solution.py, a line "# Challenge N: ..." (alone on its line) marks a slot.
The code under it, down to the next marker or the end of the function, is the
solution and is removed for challenges above the stage.

    python3 challenges/make_challenges.py           # writes every challenges/NN_*/main.py
    python3 challenges/make_challenges.py 3 out.py  # robot after challenge 3

Folder NN_* gets the robot after challenge NN; 00_starter is the starter.
Edit solution.py (never robot/main.py, which is the student's copy), then run
this, so the folders never drift from the solution.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOLUTION = os.path.join(ROOT, "challenges", "solution.py")
MARK = re.compile(r"^( *)# Challenge (\d+):")


def indent(line):
    return len(line) - len(line.lstrip(" "))


def stage(source, n):
    lines = source.split("\n")
    out = []
    skip = None  # indent of the slot being removed
    blanks = []  # blank lines seen while removing: kept only if the slot ends
    i = 0
    while i < len(lines):
        line = lines[i]
        mark = MARK.match(line)
        if skip is not None:
            if not line.strip():
                blanks.append(line)
                i += 1
                continue
            if indent(line) < skip or (mark and len(mark.group(1)) == skip):
                skip = None
                out.extend(blanks)
            else:
                blanks = []
                i += 1
                continue
        blanks = []
        out.append(line)
        i += 1
        if mark:
            pad = mark.group(1)
            while (
                i < len(lines)
                and lines[i].startswith(pad + "#")
                and not MARK.match(lines[i])
            ):
                out.append(lines[i])
                i += 1
            if int(mark.group(2)) > n:
                skip = len(pad)
    return "\n".join(out)


def main():
    with open(SOLUTION) as f:
        source = f.read()
    if len(sys.argv) > 1:
        n = int(sys.argv[1])
        dest = sys.argv[2] if len(sys.argv) > 2 else "main.py"
        targets = [(n, dest)]
    else:
        here = os.path.dirname(os.path.abspath(__file__))
        targets = []
        for name in sorted(os.listdir(here)):
            if name[:2].isdigit() and os.path.isdir(os.path.join(here, name)):
                targets.append((int(name[:2]), os.path.join(here, name, "main.py")))
    for n, dest in targets:
        with open(dest, "w") as f:
            f.write(stage(source, n))
        print("wrote", os.path.relpath(dest, ROOT), "(after challenge {})".format(n))


if __name__ == "__main__":
    main()
