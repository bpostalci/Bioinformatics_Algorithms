# Bioinformatics Algorithms 
Homeworks and solutions of CS481 Bioinformatics Algorithms (2019 Fall) course offered in Bilkent University

# Build and test

Requires `g++`, `make` and Python 3 (standard library only, used by the tests).

    make         # build all six programs
    make test    # build, then run the tests
    make clean

The tests in `tests/run_tests.py` are based on the examples in the assignment PDFs (`pdfs/`).
Tests marked `known_failure` document bugs that are not fixed yet. They do not fail the run,
but once a bug is fixed its test is reported as an unexpected success until the marker is removed.
