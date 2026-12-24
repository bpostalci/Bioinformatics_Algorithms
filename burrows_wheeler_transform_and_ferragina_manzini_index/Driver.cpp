#include "FileHelper.h"
#include "BurrowsWheelerTransform.h"
#include "FerraginaManziniIndex.h"
#include <stdio.h>
#include <string.h>
#include <chrono>
#include <iostream>
#include <string>
#include <vector>

#define DISPLAY_AND_RETURN(code) ({display_parameters(); return code; })

void display_parameters()
{
    std::string out;
    out += "usage: bwtfm [option]\n";
    out += "Options:\n";
    out += "--help                                      :  display help\n";
    out += "--index  [text].fa                          :  outputs [text].fa.bwt and [text].fa.fm index files\n";
    out += "--search [text].fa --pattern [query].fa     :  file to be searched by a specified pattern file (both text and pattern files must be supplied)\n";
    std::cout << out;
}

void generate_indexes(const char *index_file)
{
    std::string name, text;
    read_fasta(index_file, name, text);
    transform(text, index_file);
}

void search(const char *text_file, const char *pattern_file)
{
    const std::chrono::steady_clock::time_point start = std::chrono::steady_clock::now();

    std::string text_name, text, pattern_name, pattern;
    read_fasta(text_file, text_name, text);
    read_fasta(pattern_file, pattern_name, pattern);

    const FerraginaManziniIndex index(text_file);
    const std::vector<int> positions = index.search(pattern);

    const std::chrono::duration<double> elapsed = std::chrono::steady_clock::now() - start;

    if (positions.empty())
    {
        printf("Pattern %s not found in %s.\n", pattern_name.c_str(), text_name.c_str());
    }
    else
    {
        printf("Pattern %s found in %s %zu times at positions:\n", pattern_name.c_str(), text_name.c_str(), positions.size());
        for (size_t i = 0; i < positions.size(); i++)
        {
            printf("    pos %zu: %d\n", i + 1, positions[i]);
        }
    }
    printf("Search completed in %.6f seconds.\n", elapsed.count());
}

int main(int argc, char **argv)
{
    // interpret parameters
    if (argc <= 1 || strcmp(argv[1], "--help") == 0)
    {
        DISPLAY_AND_RETURN(0);
    }
    else if (strcmp(argv[1], "--index") == 0)
    {
        if (!argv[2])
        {
            DISPLAY_AND_RETURN(0);
        }
        generate_indexes(argv[2]);
    }
    else if (strcmp(argv[1], "--search") == 0)
    {
        if (!argv[2] || !argv[3] || !argv[4])
        {
            DISPLAY_AND_RETURN(0);
        }
        else if (strcmp(argv[3], "--pattern") != 0)
        {
            DISPLAY_AND_RETURN(0);
        }
        search(argv[2], argv[4]);
    }
    else if (strcmp(argv[1], "--pattern") == 0)
    {
        if (!argv[2] || !argv[3] || !argv[4])
        {
            DISPLAY_AND_RETURN(0);
        }
        else if (strcmp(argv[3], "--search") != 0)
        {
            DISPLAY_AND_RETURN(0);
        }
        search(argv[4], argv[2]);
    }

    return 0;
}
