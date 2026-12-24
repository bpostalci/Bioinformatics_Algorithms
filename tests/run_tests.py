#!/usr/bin/env python3
"""Tests for the six programs, based on the examples in pdfs/. Run with `make test`."""

import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROGRAMS = {
    "bloom": "bloom_filter/bloomFilter",
    "bwt": "burrows_wheeler_transform_and_ferragina_manzini_index/bwtfm.exe",
    "exact": "exact_pattern_matching_algorithms/driver.exe",
    "tree": "guide_tree_construction/buildUPGMA",
    "align": "sequence_alignment/allalign.exe",
    "profile": "sequence_to_profile_alignment/alignSeqToProfile",
}


def known_failure(reason):
    """Expect the test to fail because of a bug in the program that is not fixed yet."""
    def mark(test):
        test.__doc__ = "known bug: " + reason
        return unittest.expectedFailure(test)
    return mark


def setUpModule():
    # Without this, a missing binary would make every known_failure test look fine.
    missing = [p for p in PROGRAMS.values() if not os.path.isfile(os.path.join(ROOT, p))]
    if missing:
        raise RuntimeError("not built (run make first): " + ", ".join(missing))


def fasta(*records, width=None):
    """FASTA text for (title, sequence) records, on one line per sequence unless width is set."""
    out = []
    for title, seq in records:
        out.append(">" + title)
        out += [seq[i:i + width] for i in range(0, len(seq), width)] if width else [seq]
    return "\n".join(out) + "\n"


class ProgramTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name

    def write(self, name, content):
        path = os.path.join(self.dir, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(content)

    def read(self, name):
        with open(os.path.join(self.dir, name), errors="replace") as f:
            return f.read()

    def run_program(self, name, *args, code=0):
        result = subprocess.run([os.path.join(ROOT, PROGRAMS[name]), *map(str, args)],
                                cwd=self.dir, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                timeout=60)
        output = result.stdout.decode(errors="replace")
        self.assertEqual(result.returncode, code, output)
        return output


class ExactPatternMatching(ProgramTest):
    """Assignment 1"""

    ALGORITHMS = ["Brute Force", "Knuth Morris Pratt", "Rabin Karp", "Boyer Moore"]
    TEXT = ("TAAGTCTATACCATCGTAGTCTAATTAACGTTATGGTAGGAT"
            "ATCAAGGACGGAATGACCGCAGAGGCGACGTTAATGCGCCGT"
            "CAGAGACGCCCTAAAGATTGCGGTAGGGTCCCGTTGTTAAAG"
            "AGACTTGAGTGGGTGCTTGATGGGAGTGTATTAAGGGCATGT"
            "ATAAGTGTTGCTGGGTCTAAGGCATTAAAGCTGAGTCAATAG"
            "TTACATTGCAGATTAACGAGATCTGAAATTAAGGGAGAGATT"
            "CCCAGAGTGGCCTAGTACTTAAGGGCACCCACGCCGCAGGCG"
            "GCCCTACGCCCGTTAATGGTTCGAGTGCTATTCACTAACACA"
            "TTAACGGACGTTTAGTGTGGATTATAGGTGAAGGGTCTGCGC"
            "CACTCCAAGGCAGGGAACATATGTGTTGTTACTATCTTAACG")
    PATTERN = "TGGGTCTAAGGCATTAAAGCTGAGTCAATAGT"

    def check(self, text, pattern, expected, width=None):
        self.write("db/text.fa", fasta(("text", text), width=width))
        self.write("db/pattern.fa", fasta(("pattern", pattern)))
        output = self.run_program("exact")
        sections = dict(re.findall(r"~~~~~(.+?) Search~~~~~\n(.*?)(?=\n~~~~~)", output, re.S))
        self.assertEqual(sorted(sections), sorted(self.ALGORITHMS))
        for algorithm in self.ALGORITHMS:
            with self.subTest(algorithm=algorithm):
                found = re.search(r"indexes of occurences: (.*)", sections[algorithm])
                positions = [int(p) for p in found.group(1).split(", ")] if found else []
                self.assertEqual(positions, expected)

    def test_assignment_example(self):
        self.assertEqual(self.TEXT.index(self.PATTERN) + 1, 180)
        self.check(self.TEXT, self.PATTERN, [180])

    @known_failure("line breaks inside a sequence overflow the read buffer")
    def test_assignment_example_multiline(self):
        self.check(self.TEXT, self.PATTERN, [180], width=42)

    def test_several_occurrences(self):
        self.check("ACGTACCTTACGTACGGGACGTAC", "ACGTAC", [1, 10, 19])

    def test_no_occurrence(self):
        self.check(self.TEXT, "ACGTACGTACGT", [])


class BurrowsWheeler(ProgramTest):
    """Assignment 2"""

    def index(self, content):
        self.write("text.fa", content)
        self.run_program("bwt", "--index", "text.fa")
        return self.read("text.fa.bwt"), self.read("text.fa.fm").splitlines()

    def test_index(self):
        # The .fm format is the program's own: occurrence table, first positions,
        # suffix array, letter counts.
        bwt, fm = self.index("banana")
        self.assertEqual(bwt, "annb$aa")
        self.assertEqual(sorted(fm[0].split("-")), [
            "$:0,0,0,0,1,1,1", "a:1,1,1,1,1,2,3", "b:0,0,0,1,1,1,1", "n:0,1,2,2,2,2,2"])
        self.assertEqual(fm[2], "6,5,3,1,0,4,2")
        self.assertEqual(sorted(fm[3].split(",")), ["$1", "a3", "b1", "n2"])

    @known_failure("the FASTA title line is indexed as part of the text")
    def test_index_skips_fasta_title(self):
        bwt, _ = self.index(fasta(("text", "ACAACG")))
        self.assertEqual(bwt, "GC$AAAC")

    @known_failure("search prints both files instead of searching")
    def test_search(self):
        self.index(fasta(("mytext", "ACAACGACA")))
        self.write("query.fa", fasta(("query", "ACA")))
        output = self.run_program("bwt", "--search", "text.fa", "--pattern", "query.fa")
        self.assertIn("found in mytext 2 times", output)
        positions = [int(p) for p in re.findall(r"pos \d+: (\d+)", output)]
        self.assertEqual(sorted(positions), [1, 7])


class SequenceAlignment(ProgramTest):
    """Assignment 3"""

    FILES = {"global": "global-naiveGap.aln", "aglobal": "global-affineGap.aln",
             "local": "local-naiveGap.aln", "alocal": "local-affineGap.aln"}
    S1 = ("TCGACCCAAGTAGGGAAAGAATATCAACACAAAGGCTCGAGAAGAGCCACC"
          "CCATGAGCCACCGCATCTACCCCGTGCCCCAGCAAATTAAGAATAG")
    S2 = ("TCGACCCATGTAGGGAAAGCATATCAATTTCACAAAGGCTCGAGAAGAGCC"
          "ACATGAGCCACCGCATCTACCCCAGCAAATTAAGAAAAG")

    def align(self, mode, s1, s2, gapopen=-5, gapext=-2, width=None):
        """Return the reported score and the two aligned rows."""
        self.write("sequences.fasta", fasta(("first", s1), ("second_one", s2), width=width))
        self.run_program("align", "--mode", mode, "--input", "sequences.fasta",
                         "--gapopen", gapopen, "--gapext", gapext)
        lines = self.read(self.FILES[mode]).splitlines()
        rows = {"first": "", "second_one": ""}
        for line in lines[1:]:
            if line:
                title, _, row = line.partition(" ")
                rows[title] += row.strip(" ")
                self.assertLessEqual(len(row.strip(" ")), 60)
        return int(re.fullmatch(r"Score = (-?\d+)", lines[0]).group(1)), rows["first"], rows["second_one"]

    def check(self, mode, s1, s2, expected_score, gapopen=-5, gapext=-2, width=None):
        """Check the score, and that the alignment is a valid one with that score.

        Several alignments can share the best score, so the rows are not compared with
        fixed text (the example in the PDF is only one of the best alignments).
        """
        score, row1, row2 = self.align(mode, s1, s2, gapopen, gapext, width)
        self.assertEqual(score, expected_score)
        self.assertEqual(len(row1), len(row2))
        part1, part2 = row1.replace("-", ""), row2.replace("-", "")
        if mode.endswith("global"):
            self.assertEqual((part1, part2), (s1, s2))
        else:
            self.assertIn(part1, s1)
            self.assertIn(part2, s2)
        affine = mode in ("aglobal", "alocal")
        self.assertEqual(self.rescore(row1, row2, gapopen, gapext if affine else None), score)

    @staticmethod
    def rescore(row1, row2, gapopen, gapext):
        total, gap = 0, None
        for a, b in zip(row1, row2):
            current = 1 if a == "-" else 2 if b == "-" else None
            if current is None:
                total += 2 if a == b else -3
            elif gapext is None:
                total += gapopen
            else:
                total += gapext + (gapopen if current != gap else 0)
            gap = current
        return total

    def test_assignment_example_affine_global(self):
        # 118 is the score printed in the PDF.
        self.check("aglobal", self.S1, self.S2, 118, width=51)

    def test_assignment_example_global(self):
        self.check("global", self.S1, self.S2, 94, width=51)

    def test_local(self):
        self.check("local", "CCCGATTACACCC", "TTTGATTACATTT", 14)

    def test_affine_local(self):
        self.check("alocal", "CCCGATTACAGATTACACCC", "TTTGATTACAAGATTACATTT", 21)

    @known_failure("local alignments leave out mismatched letters")
    def test_assignment_example_local(self):
        self.check("local", self.S1, self.S2, 102, width=51)

    @known_failure("local alignments leave out mismatched letters")
    def test_assignment_example_affine_local(self):
        self.check("alocal", self.S1, self.S2, 118, width=51)

    @known_failure("local traceback continues past the start of the alignment (score 0)")
    def test_local_stops_at_zero(self):
        self.check("local", "ACCCCGATTACA", "ACGGGGATTACA", 14)

    @known_failure("a gap at the start of a global alignment is read one letter off")
    def test_global_leading_gap(self):
        self.check("global", "ACGT", "GTACGT", -2)

    @known_failure("affine traceback can leave a gap before the gap ends")
    def test_affine_global_traceback(self):
        self.check("aglobal", "AGTCGA", "AGATC", -8)

    @known_failure("a gap directly after a leading gap is not charged for opening")
    def test_affine_global_gap_after_leading_gap(self):
        # Six mismatches (-18) beat two gaps of six (2 * (-5 - 6) = -22).
        self.check("aglobal", "AAAAAA", "CCCCCC", -18, gapopen=-5, gapext=-1)


class SequenceToProfile(ProgramTest):
    """Assignment 4"""

    PROFILE = [("sequence1", "ATAC---CTAATTGGAGATGATCAAATTTATAAT"),
               ("sequence2", "TTAT---CTAATTGGCGACGATCAAATTTATAAT"),
               ("sequence3", "ATAT---CTAATTGGTGATGATCAAATTTATAAT"),
               ("sequence4", "ATCA---TTAATTGGAGATGATCAATCCTAATGA"),
               ("sequence5", "CTGTACTTTTATTGGTGATAGTCAAATCTATAAT")]

    def align(self, sequence):
        self.write("profile.aln", "".join(f"{t} {s}\n" for t, s in self.PROFILE))
        self.write("seq.fasta", f"> sequence\n{sequence}\n")
        self.run_program("profile", "--fasta", "seq.fasta", "--aln", "profile.aln",
                         "--out", "seq.aln", "--gap", -2, "--match", 1, "--mismatch", -1)
        return [tuple(line.split()) for line in self.read("seq.aln").splitlines()]

    def test_assignment_example_output(self):
        # The PDF's output row has one more A than its input sequence; this uses the
        # sequence from the output row.
        self.assertEqual(self.align("CTAGATAATTGGAGATGATCAAATTTATAAT"),
                         self.PROFILE + [("sequence", "CTAG---ATAATTGGAGATGATCAAATTTATAAT")])

    def test_assignment_example_input(self):
        self.assertEqual(self.align("CTAGATAATTGGAGATGATCAAATTTATAT"),
                         self.PROFILE + [("sequence", "CTAG---ATAATTGGAGATGATCAAATTTAT-AT")])


class GuideTree(ProgramTest):
    """Assignment 5"""

    SEQUENCES = [("A", "CTAGATAATTGCCAGATGATCAAATTTATAT"),
                 ("B", "CTAGATAATCATGCTAGCTAGTGCACAAATTTATAT"),
                 ("C", "CTAGATAATTGGAATGTCGATCGATCG")]

    def build(self, width=None):
        self.write("sequences.fasta", fasta(*self.SEQUENCES, width=width))
        self.run_program("tree", "--fasta", "sequences.fasta", "--match", 5, "--mismatch", -3,
                         "--gapopen", -8, "--gapext", -1, "--out", "sequences.tree")
        return self.parse(self.read("sequences.tree"))

    @classmethod
    def parse(cls, newick):
        """Newick text to nested frozensets of (child, branch length), ignoring child order."""
        tokens = re.findall(r"[(),:;]|[^(),:;\s]+", newick)

        def node():
            token = tokens.pop(0)
            if token != "(":
                return token
            children = []
            while token != ")":
                child = node()
                assert tokens.pop(0) == ":"
                children.append((child, float(tokens.pop(0))))
                token = tokens.pop(0)
            return frozenset(children)

        tree = node()
        assert tokens == [";"], tokens
        return tree

    @classmethod
    def shape(cls, tree):
        return tree if isinstance(tree, str) else frozenset(cls.shape(child) for child, _ in tree)

    EXPECTED = "((A:4.5, B:4.5):2.75, C:7.25);"

    def test_assignment_example_shape(self):
        self.assertEqual(self.shape(self.build()), self.shape(self.parse(self.EXPECTED)))

    @known_failure("inner branches get the full cluster height, not the height above the child")
    def test_assignment_example(self):
        self.assertEqual(self.build(), self.parse(self.EXPECTED))

    @known_failure("sequences split over several lines are not joined")
    def test_multiline_fasta(self):
        self.assertEqual(self.shape(self.build(width=20)), self.shape(self.parse(self.EXPECTED)))


class BloomFilter(ProgramTest):
    """Assignment 6. The PDF gives no example data."""

    REFERENCE = "CTAGATAATTGCCAGATGATCAAATTTATAT"

    def counts(self, reference, query, kmer, flags=("--ref", "--query", "--kmer", "--bloomsize")):
        """Return the numbers of k-mers indexed, scanned and found."""
        self.write("reference.fasta", reference)
        self.write("query.fasta", query)
        values = ("reference.fasta", "query.fasta", kmer, 100000)
        output = self.run_program("bloom", *(x for pair in zip(flags, values) for x in pair))
        return tuple(int(n) for n in re.findall(r"^Number of k-mers.*: (\d+)$", output, re.M))

    def test_counts(self):
        # 31 letters hold 27 5-mers; the 4-letter sequences are shorter than k and skipped.
        # GGGGG and CCCCC are not in the reference, on either strand.
        self.assertEqual(self.counts(fasta(("A", self.REFERENCE), ("B", "GGGG")),
                                     fasta(("C", self.REFERENCE), ("D", "GGGGGG"), ("E", "CCCC")),
                                     5), (27, 29, 27))

    def test_short_flags(self):
        records = fasta(("A", self.REFERENCE))
        self.assertEqual(self.counts(records, records, 5, flags=("-r", "-q", "-k", "-b")),
                         (27, 27, 27))

    def test_documented_flags_are_accepted(self):
        with open(os.path.join(ROOT, "bloom_filter/README.md")) as f:
            documented = re.findall(r"(--\w+)\s+or (-\w)", f.read())
        usage = self.run_program("bloom", code=1)
        self.assertEqual(re.findall(r"(--\w+)\s+or (-\w)", usage), documented)
        self.assertEqual(documented, [("--ref", "-r"), ("--query", "-q"),
                                      ("--kmer", "-k"), ("--bloomsize", "-b")])

    def test_unknown_flag_prints_usage(self):
        self.assertIn("usage: bloomFilter", self.run_program("bloom", "--unknown", "x", code=1))

    @known_failure("reverse complements are not treated as the same k-mer")
    def test_reverse_complement(self):
        reverse = self.REFERENCE[::-1].translate(str.maketrans("ACGT", "TGCA"))
        self.assertEqual(self.counts(fasta(("A", self.REFERENCE)), fasta(("B", reverse)), 11),
                         (21, 21, 21))

    @known_failure("sequences split over several lines are not joined")
    def test_multiline_fasta(self):
        records = fasta(("A", self.REFERENCE), width=10)
        self.assertEqual(self.counts(records, records, 5), (27, 27, 27))


if __name__ == "__main__":
    sys.exit(unittest.main(verbosity=2))
