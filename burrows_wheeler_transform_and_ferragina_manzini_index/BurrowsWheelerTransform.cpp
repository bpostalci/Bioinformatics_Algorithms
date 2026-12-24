#include "BurrowsWheelerTransform.h"
#include "FileHelper.h"
#include <algorithm>
#include <iostream>
#include <map>
#include <vector>

static std::vector<int> generate_suffix_array(const std::string &text);
static std::string generate_bwt(const std::vector<int> &suffix_arr, const std::string &text);
static std::map<char, int> generate_count_table(const std::string &bwt);
static std::map<char, int> generate_rank_table(const std::map<char, int> &count_table);
static void append_number(std::string &out, int num);
static void append_occurrence_table(std::string &out, const std::string &bwt, const std::map<char, int> &count_table);
static void append_char_table(std::string &out, const std::map<char, int> &table);

void transform(const std::string &text, const char *index_file)
{
    const std::string terminated_text = text + '$';
    const std::vector<int> suffix_arr = generate_suffix_array(terminated_text);
    const std::string bwt = generate_bwt(suffix_arr, terminated_text);
    const std::map<char, int> count_table = generate_count_table(bwt);

    std::string fm;
    append_occurrence_table(fm, bwt, count_table);
    append_char_table(fm, generate_rank_table(count_table));
    for (size_t i = 0; i < suffix_arr.size(); i++)
    {
        if (i > 0)
        {
            fm += ',';
        }
        append_number(fm, suffix_arr[i]);
    }
    fm += '\n';
    append_char_table(fm, count_table);

    const std::string bwt_path = std::string(index_file) + ".bwt";
    const std::string fm_path = std::string(index_file) + ".fm";
    write_file(bwt_path, bwt);
    std::cout << ".bwt index file => " << bwt_path << std::endl;
    write_file(fm_path, fm);
    std::cout << ".fm index file => " << fm_path << std::endl;
}

// Prefix doubling with counting sort, O(n log n) even for highly repetitive texts.
// Text must end with a unique '$' that is smaller than all other characters.
static std::vector<int> generate_suffix_array(const std::string &text)
{
    const int n = text.length();
    int num_of_classes = 256;
    std::vector<int> suffix_arr(n), order(n), rank(n), new_rank(n);
    std::vector<int> bucket(std::max(num_of_classes, n) + 1);

    // sort by the first character
    for (int i = 0; i < n; i++)
    {
        rank[i] = (unsigned char)text[i];
        order[i] = i;
    }

    for (int k = 0;; k = (k == 0) ? 1 : k * 2)
    {
        if (k > 0)
        {
            // order by the second half: suffixes without one come first
            int p = 0;
            for (int i = n - k; i < n; i++)
            {
                order[p++] = i;
            }
            for (int i = 0; i < n; i++)
            {
                if (suffix_arr[i] >= k)
                {
                    order[p++] = suffix_arr[i] - k;
                }
            }
        }

        // stable counting sort by the first half
        std::fill(bucket.begin(), bucket.begin() + num_of_classes + 1, 0);
        for (int i = 0; i < n; i++)
        {
            bucket[rank[i] + 1]++;
        }
        for (int c = 0; c < num_of_classes; c++)
        {
            bucket[c + 1] += bucket[c];
        }
        for (int i = 0; i < n; i++)
        {
            suffix_arr[bucket[rank[order[i]]]++] = order[i];
        }

        // give equal prefixes the same rank
        new_rank[suffix_arr[0]] = 0;
        num_of_classes = 1;
        for (int i = 1; i < n; i++)
        {
            const int a = suffix_arr[i - 1], b = suffix_arr[i];
            const int a_second = (a + k < n) ? rank[a + k] : -1;
            const int b_second = (b + k < n) ? rank[b + k] : -1;
            if (rank[a] != rank[b] || a_second != b_second)
            {
                num_of_classes++;
            }
            new_rank[b] = num_of_classes - 1;
        }
        rank.swap(new_rank);

        if (num_of_classes == n)
        {
            return suffix_arr;
        }
    }
}

static std::string generate_bwt(const std::vector<int> &suffix_arr, const std::string &text)
{
    std::string bwt(text.length(), '\0');
    for (size_t i = 0; i < suffix_arr.size(); i++)
    {
        bwt[i] = text[(suffix_arr[i] == 0) ? text.length() - 1 : suffix_arr[i] - 1];
    }
    return bwt;
}

static std::map<char, int> generate_count_table(const std::string &bwt)
{
    std::map<char, int> table;
    for (size_t i = 0; i < bwt.length(); i++)
    {
        table[bwt[i]]++;
    }
    return table;
}

static std::map<char, int> generate_rank_table(const std::map<char, int> &count_table)
{
    std::map<char, int> table;
    int row = 0;
    for (std::map<char, int>::const_iterator it = count_table.begin(); it != count_table.end(); ++it)
    {
        table[it->first] = row;
        row += it->second;
    }
    return table;
}

static void append_number(std::string &out, int num)
{
    char digits[12];
    int i = sizeof(digits);
    do
    {
        digits[--i] = '0' + num % 10;
        num /= 10;
    } while (num != 0);
    out.append(digits + i, sizeof(digits) - i);
}

static void append_occurrence_table(std::string &out, const std::string &bwt, const std::map<char, int> &count_table)
{
    for (std::map<char, int>::const_iterator it = count_table.begin(); it != count_table.end(); ++it)
    {
        if (it != count_table.begin())
        {
            out += '-';
        }
        out += it->first;
        out += ':';
        int cnt = 0;
        for (size_t i = 0; i < bwt.length(); i++)
        {
            if (i > 0)
            {
                out += ',';
            }
            cnt += (bwt[i] == it->first);
            append_number(out, cnt);
        }
    }
    out += '\n';
}

static void append_char_table(std::string &out, const std::map<char, int> &table)
{
    for (std::map<char, int>::const_iterator it = table.begin(); it != table.end(); ++it)
    {
        if (it != table.begin())
        {
            out += ',';
        }
        out += it->first;
        append_number(out, it->second);
    }
    out += '\n';
}
