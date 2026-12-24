#!/usr/bin/env python3
"""Compares bwtfm with a naive search. Usage: test_search.py ./bwtfm.exe"""
import os
import random
import re
import subprocess
import sys
import tempfile

EXE = os.path.abspath(sys.argv[1])

# example sequences of homework 1, which homework 2 refers to for its input format
HW1_TEXT = """TAAGTCTATACCATCGTAGTCTAATTAACGTTATGGTAGGAT
ATCAAGGACGGAATGACCGCAGAGGCGACGTTAATGCGCCGT
CAGAGACGCCCTAAAGATTGCGGTAGGGTCCCGTTGTTAAAG
AGACTTGAGTGGGTGCTTGATGGGAGTGTATTAAGGGCATGT
ATAAGTGTTGCTGGGTCTAAGGCATTAAAGCTGAGTCAATAG
TTACATTGCAGATTAACGAGATCTGAAATTAAGGGAGAGATT
CCCAGAGTGGCCTAGTACTTAAGGGCACCCACGCCGCAGGCG
GCCCTACGCCCGTTAATGGTTCGAGTGCTATTCACTAACACA
TTAACGGACGTTTAGTGTGGATTATAGGTGAAGGGTCTGCGC
CACTCCAAGGCAGGGAACATATGTGTTGTTACTATCTTAACG"""
HW1_PATTERN = "TGGGTCTAAGGCATTAAAGCTGAGTCAATAGT"


def write(path, content):
    with open(path, "w", newline="") as f:
        f.write(content)


def naive_search(text, pattern):
    return [i + 1 for i in range(len(text) - len(pattern) + 1) if text.startswith(pattern, i)]


def check(directory, text, patterns, newline="\n"):
    text_path = os.path.join(directory, "text.fa")
    pattern_path = os.path.join(directory, "pattern.fa")
    write(text_path, ">my_text a description" + newline + text.replace("\n", newline) + newline)
    subprocess.run([EXE, "--index", text_path], check=True, stdout=subprocess.DEVNULL)

    sequence = text.replace("\n", "")
    for pattern in patterns:
        write(pattern_path, ">my_query" + newline + pattern + newline)
        out = subprocess.run([EXE, "--search", text_path, "--pattern", pattern_path],
                             check=True, stdout=subprocess.PIPE, universal_newlines=True).stdout
        expected = naive_search(sequence, pattern)
        lines = out.splitlines()
        if expected:
            header = "Pattern my_query found in my_text %d times at positions:" % len(expected)
        else:
            header = "Pattern my_query not found in my_text."
        body = ["    pos %d: %d" % (i + 1, pos) for i, pos in enumerate(expected)]
        assert lines[:-1] == [header] + body, "text=%s pattern=%s\n%s" % (sequence, pattern, out)
        assert re.match(r"Search completed in [0-9.]+ seconds\.$", lines[-1]), out
    return len(patterns)


def main():
    random.seed(481)
    count = 0
    with tempfile.TemporaryDirectory() as directory:
        assert naive_search(HW1_TEXT.replace("\n", ""), HW1_PATTERN) == [180]
        count += check(directory, HW1_TEXT, [HW1_PATTERN, "TTAACG", "A", "GGGGGG"])
        count += check(directory, HW1_TEXT, [HW1_PATTERN, "TTAACG"], newline="\r\n")
        count += check(directory, "GATTACA", ["A", "TTA", "GATTACA", "CAG", "GATTACAG", "N"])
        count += check(directory, "AAAAAAAA", ["A", "AAA", "AAAAAAAA", "AAAAAAAAA", "C"])
        count += check(directory, "ACACACAC", ["ACA", "CAC", "AC", "CC"])
        count += check(directory, "G", ["G", "A", "GG"])
        for _ in range(100):
            alphabet = random.choice(["AC", "ACGT"])
            text = "".join(random.choice(alphabet) for _ in range(random.randint(1, 200)))
            patterns = ["".join(random.choice(alphabet) for _ in range(random.randint(1, 6))) for _ in range(5)]
            start = random.randrange(len(text))
            patterns.append(text[start:start + random.randint(1, 30)])
            count += check(directory, text, patterns)
    print("%d searches match the naive search" % count)


if __name__ == "__main__":
    main()
