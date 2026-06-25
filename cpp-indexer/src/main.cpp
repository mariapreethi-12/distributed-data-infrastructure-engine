#include "RecordIndex.h"

#include <fstream>
#include <iostream>

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cerr << "usage: indexer <records.jsonl>\n";
        return 1;
    }

    std::ifstream input(argv[1]);
    if (!input) {
        std::cerr << "unable to open input file\n";
        return 1;
    }

    RecordIndex index;
    std::string line;
    while (std::getline(input, line)) {
        if (!line.empty()) {
            index.add(parseJsonLine(line));
        }
    }

    std::cout << "indexed_records=" << index.size() << "\n";
    for (const auto& record : index.topK(3)) {
        std::cout << record.id << "," << record.category << "," << record.region << "," << record.score << "\n";
    }
    return 0;
}

