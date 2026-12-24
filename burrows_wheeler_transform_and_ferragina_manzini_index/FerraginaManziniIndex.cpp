#include "FerraginaManziniIndex.h"
#include "FileHelper.h"
#include <stdio.h>
#include <stdlib.h>
#include <algorithm>

// reads the number at pos and moves pos to the character after it
static int parse_number(const std::string &str, size_t &pos)
{
    int num = 0;
    while (pos < str.length() && str[pos] >= '0' && str[pos] <= '9')
    {
        num = num * 10 + (str[pos++] - '0');
    }
    return num;
}

// reads comma separated numbers and moves pos to the character after the list
static std::vector<int> parse_list(const std::string &str, size_t &pos, size_t expected_len)
{
    std::vector<int> list;
    list.reserve(expected_len);
    list.push_back(parse_number(str, pos));
    while (pos < str.length() && str[pos] == ',')
    {
        list.push_back(parse_number(str, ++pos));
    }
    return list;
}

static void check_index(bool valid, const std::string &index_file)
{
    if (!valid)
    {
        fprintf(stderr, "index files of %s are not valid, run --index again\n", index_file.c_str());
        exit(1);
    }
}

FerraginaManziniIndex::FerraginaManziniIndex(const std::string &index_file)
{
    std::string fm;
    read_file(index_file + ".bwt", bwt);
    read_file(index_file + ".fm", fm);
    const size_t len = bwt.length();
    size_t pos = 0;

    // occurrence table
    while (pos + 1 < fm.length() && fm[pos + 1] == ':')
    {
        const char ch = fm[pos];
        pos += 2;
        std::vector<int> &list = occurrence_table[ch];
        list = parse_list(fm, pos, len);
        check_index(list.size() == len && pos < fm.length(), index_file);
        pos++; // '-' or '\n'
    }

    // rank table
    while (pos < fm.length() && fm[pos] != '\n')
    {
        const char ch = fm[pos++];
        rank_table[ch] = parse_number(fm, pos);
        check_index(occurrence_table.count(ch) == 1, index_file);
        if (pos < fm.length() && fm[pos] == ',')
        {
            pos++;
        }
    }
    check_index(len > 0 && rank_table.size() == occurrence_table.size(), index_file);
    pos++;

    suffix_arr = parse_list(fm, pos, len);
    check_index(suffix_arr.size() == len, index_file);
}

std::vector<int> FerraginaManziniIndex::search(const std::string &pattern) const
{
    // rows [first, last) of the sorted rotations start with the processed suffix of the pattern
    int first = 0;
    int last = bwt.length();
    for (size_t i = pattern.length(); i > 0 && first < last; i--)
    {
        const std::map<char, int>::const_iterator rank = rank_table.find(pattern[i - 1]);
        if (rank == rank_table.end())
        {
            return std::vector<int>();
        }
        const std::vector<int> &occurrences = occurrence_table.find(pattern[i - 1])->second;
        first = rank->second + ((first > 0) ? occurrences[first - 1] : 0);
        last = rank->second + occurrences[last - 1];
    }

    std::vector<int> positions;
    for (int row = first; row < last; row++)
    {
        positions.push_back(suffix_arr[row] + 1);
    }
    std::sort(positions.begin(), positions.end());
    return positions;
}
