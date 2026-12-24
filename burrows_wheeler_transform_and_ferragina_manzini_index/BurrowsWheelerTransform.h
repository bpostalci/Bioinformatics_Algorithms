#pragma once

#include <string>

// writes [index_file].bwt and [index_file].fm for the given text
//
// The .fm file has four lines:
//   1. occurrence table: for each character c, c:n0,n1,... where ni is the number of
//      c's in bwt[0..i]. Characters are separated by '-'.
//   2. rank table: for each character, its first row in the sorted (first) column
//   3. suffix array (0-based)
//   4. count table: for each character, its number of occurrences
void transform(const std::string &text, const char *index_file);
