#pragma once

#include <string>

// reads a single-sequence FASTA file. The name is the first word of the '>' line
// (the file path if there is no such line), the sequence is all other lines joined.
void read_fasta(const char *file_path, std::string &name, std::string &sequence);
void read_file(const std::string &file_path, std::string &content);
void write_file(const std::string &file_path, const std::string &content);
