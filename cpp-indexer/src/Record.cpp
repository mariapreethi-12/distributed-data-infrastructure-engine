#include "Record.h"

#include <algorithm>
#include <cctype>
#include <stdexcept>

namespace {
std::string extractString(const std::string& line, const std::string& key) {
    const std::string marker = "\"" + key + "\":\"";
    const auto start = line.find(marker);
    if (start == std::string::npos) {
        throw std::invalid_argument("missing string field: " + key);
    }
    const auto valueStart = start + marker.size();
    const auto valueEnd = line.find('"', valueStart);
    if (valueEnd == std::string::npos) {
        throw std::invalid_argument("unterminated string field: " + key);
    }
    return line.substr(valueStart, valueEnd - valueStart);
}

double extractDouble(const std::string& line, const std::string& key) {
    const std::string marker = "\"" + key + "\":";
    const auto start = line.find(marker);
    if (start == std::string::npos) {
        throw std::invalid_argument("missing numeric field: " + key);
    }
    const auto valueStart = start + marker.size();
    const auto valueEnd = line.find_first_of(",}", valueStart);
    return std::stod(line.substr(valueStart, valueEnd - valueStart));
}
}

Record parseJsonLine(const std::string& line) {
    return Record{
        extractString(line, "id"),
        extractString(line, "category"),
        extractString(line, "region"),
        extractString(line, "source_system"),
        extractString(line, "event_time"),
        extractDouble(line, "score"),
        extractString(line, "title"),
    };
}

std::string normalizeToken(std::string token) {
    token.erase(
        std::remove_if(token.begin(), token.end(), [](unsigned char c) {
            return !std::isalnum(c);
        }),
        token.end()
    );
    std::transform(token.begin(), token.end(), token.begin(), [](unsigned char c) {
        return static_cast<char>(std::tolower(c));
    });
    return token;
}

