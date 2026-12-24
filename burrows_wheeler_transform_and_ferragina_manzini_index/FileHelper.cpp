#include "FileHelper.h"
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>

void read_file(const std::string &file_path, std::string &content)
{
	FILE *fp = fopen(file_path.c_str(), "rb");
	if (fp == NULL)
	{
		fprintf(stderr, "%s cannot be opened...\n", file_path.c_str());
		exit(1);
	}

	content.clear();
	char chunk[65536];
	size_t len;
	while ((len = fread(chunk, 1, sizeof(chunk), fp)) > 0)
	{
		content.append(chunk, len);
	}
	bool failed = ferror(fp);
	fclose(fp);
	if (failed)
	{
		fprintf(stderr, "%s cannot be read...\n", file_path.c_str());
		exit(1);
	}
}

void write_file(const std::string &file_path, const std::string &content)
{
	FILE *fp = fopen(file_path.c_str(), "wb");
	if (fp == NULL)
	{
		fprintf(stderr, "%s cannot be opened...\n", file_path.c_str());
		exit(1);
	}
	bool failed = fwrite(content.data(), 1, content.length(), fp) != content.length();
	failed = (fclose(fp) != 0) || failed;
	if (failed)
	{
		fprintf(stderr, "%s cannot be written...\n", file_path.c_str());
		exit(1);
	}
}

void read_fasta(const char *file_path, std::string &name, std::string &sequence)
{
	std::string content;
	read_file(file_path, content);

	name.clear();
	sequence.clear();
	bool has_header = false;

	size_t pos = 0;
	while (pos < content.length())
	{
		size_t end = content.find('\n', pos);
		if (end == std::string::npos)
		{
			end = content.length();
		}

		if (content[pos] == '>')
		{
			if (has_header || !sequence.empty())
			{
				fprintf(stderr, "%s must contain a single sequence\n", file_path);
				exit(1);
			}
			has_header = true;

			size_t i = pos + 1;
			while (i < end && isspace((unsigned char)content[i]))
			{
				i++;
			}
			while (i < end && !isspace((unsigned char)content[i]))
			{
				name += content[i++];
			}
		}
		else
		{
			for (size_t i = pos; i < end; i++)
			{
				unsigned char ch = content[i];
				if (isspace(ch))
				{
					continue;
				}
				// also keeps the '$' terminator of the BWT out of the sequence
				if (!isalpha(ch))
				{
					fprintf(stderr, "%s contains an invalid character: '%c'\n", file_path, ch);
					exit(1);
				}
				sequence += ch;
			}
		}
		pos = end + 1;
	}

	if (sequence.empty())
	{
		fprintf(stderr, "%s does not contain a sequence\n", file_path);
		exit(1);
	}
	if (name.empty())
	{
		name = file_path;
	}
}
