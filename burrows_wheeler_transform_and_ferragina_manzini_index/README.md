# Usage
##### bwtfm [option]
#####        Options:
#####        --help                                      :  display help
#####        --index  [text].fa                          :  outputs [text].fa.bwt and [text].fa.fm index files
#####        --search [text].fa --pattern [query].fa     :  file to be searched by a specified pattern file (both text and pattern files must be supplied)


Text and pattern files are FASTA files with a single sequence. Matching is case-sensitive. Run `--index` once before `--search`, and again whenever the text file changes.

# Example
```
$ make
$ ./bwtfm.exe --index db/text.fa
.bwt index file => db/text.fa.bwt
.fm index file => db/text.fa.fm
$ ./bwtfm.exe --search db/text.fa --pattern db/pattern.fa
Pattern pattern found in text 2 times at positions:
    pos 1: 2
    pos 2: 4
Search completed in 0.000085 seconds.
```
Positions are 1-based.

# Test
`make test` compares the search results with a naive search (requires Python 3).
