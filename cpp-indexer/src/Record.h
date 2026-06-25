#pragma once

#include <string>

struct Record {
    std::string id;
    std::string category;
    std::string region;
    std::string sourceSystem;
    std::string eventTime;
    double score{};
    std::string title;
};

Record parseJsonLine(const std::string& line);
std::string normalizeToken(std::string token);

