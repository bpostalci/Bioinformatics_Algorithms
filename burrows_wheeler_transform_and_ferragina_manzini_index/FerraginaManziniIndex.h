#pragma once

#include <map>
#include <string>
#include <vector>

class FerraginaManziniIndex
{
public:
    // loads [index_file].bwt and [index_file].fm
    explicit FerraginaManziniIndex(const std::string &index_file);

    // returns the 1-based positions of all exact matches in increasing order
    std::vector<int> search(const std::string &pattern) const;

private:
    std::string bwt;
    std::map<char, std::vector<int> > occurrence_table;
    std::map<char, int> rank_table;
    std::vector<int> suffix_arr;
};
