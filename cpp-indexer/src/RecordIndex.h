#pragma once

#include "Record.h"

#include <list>
#include <optional>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

class RecordIndex {
public:
    explicit RecordIndex(std::size_t cacheCapacity = 128);

    void add(Record record);
    std::optional<Record> getById(const std::string& id);
    std::vector<Record> filter(const std::string& region, const std::string& category);
    std::vector<Record> search(const std::string& term) const;
    std::vector<Record> topK(std::size_t k) const;
    std::vector<std::string> reachableSources(const std::string& source) const;
    std::size_t size() const;

private:
    using CacheEntry = std::pair<std::string, Record>;

    std::unordered_map<std::string, Record> byId_;
    std::unordered_map<std::string, std::vector<std::string>> byRegionCategory_;
    std::unordered_map<std::string, std::unordered_set<std::string>> inverted_;
    std::unordered_map<std::string, std::unordered_set<std::string>> sourceGraph_;
    std::list<CacheEntry> cacheOrder_;
    std::unordered_map<std::string, std::list<CacheEntry>::iterator> cache_;
    std::size_t cacheCapacity_;

    void cachePut(const Record& record);
    std::optional<Record> cacheGet(const std::string& id);
};

