#include "RecordIndex.h"

#include <algorithm>
#include <queue>
#include <sstream>

RecordIndex::RecordIndex(std::size_t cacheCapacity) : cacheCapacity_(cacheCapacity) {}

void RecordIndex::add(Record record) {
    const std::string id = record.id;
    const std::string key = record.region + "|" + record.category;
    byRegionCategory_[key].push_back(id);

    std::istringstream words(record.title);
    std::string word;
    while (words >> word) {
        const std::string token = normalizeToken(word);
        if (!token.empty()) {
            inverted_[token].insert(id);
        }
    }

    if (!record.sourceSystem.empty()) {
        sourceGraph_[record.sourceSystem].insert(record.region);
        sourceGraph_[record.region].insert(record.category);
    }

    byId_[id] = std::move(record);
}

std::optional<Record> RecordIndex::getById(const std::string& id) {
    if (auto cached = cacheGet(id)) {
        return cached;
    }
    const auto found = byId_.find(id);
    if (found == byId_.end()) {
        return std::nullopt;
    }
    cachePut(found->second);
    return found->second;
}

std::vector<Record> RecordIndex::filter(const std::string& region, const std::string& category) {
    const std::string key = region + "|" + category;
    std::vector<Record> result;
    for (const auto& id : byRegionCategory_[key]) {
        if (auto record = getById(id)) {
            result.push_back(*record);
        }
    }
    std::sort(result.begin(), result.end(), [](const Record& left, const Record& right) {
        return left.eventTime > right.eventTime;
    });
    return result;
}

std::vector<Record> RecordIndex::search(const std::string& term) const {
    std::vector<Record> result;
    const auto found = inverted_.find(normalizeToken(term));
    if (found == inverted_.end()) {
        return result;
    }
    for (const auto& id : found->second) {
        result.push_back(byId_.at(id));
    }
    std::sort(result.begin(), result.end(), [](const Record& left, const Record& right) {
        return left.score > right.score;
    });
    return result;
}

std::vector<Record> RecordIndex::topK(std::size_t k) const {
    auto compare = [](const Record& left, const Record& right) {
        return left.score > right.score;
    };
    std::priority_queue<Record, std::vector<Record>, decltype(compare)> heap(compare);
    for (const auto& [_, record] : byId_) {
        heap.push(record);
        if (heap.size() > k) {
            heap.pop();
        }
    }
    std::vector<Record> result;
    while (!heap.empty()) {
        result.push_back(heap.top());
        heap.pop();
    }
    std::sort(result.begin(), result.end(), [](const Record& left, const Record& right) {
        return left.score > right.score;
    });
    return result;
}

std::vector<std::string> RecordIndex::reachableSources(const std::string& source) const {
    std::vector<std::string> result;
    std::unordered_set<std::string> visited;
    std::queue<std::string> queue;
    queue.push(source);
    visited.insert(source);

    while (!queue.empty()) {
        const auto current = queue.front();
        queue.pop();
        result.push_back(current);
        const auto edges = sourceGraph_.find(current);
        if (edges == sourceGraph_.end()) {
            continue;
        }
        for (const auto& next : edges->second) {
            if (!visited.count(next)) {
                visited.insert(next);
                queue.push(next);
            }
        }
    }
    return result;
}

std::size_t RecordIndex::size() const {
    return byId_.size();
}

void RecordIndex::cachePut(const Record& record) {
    if (cacheCapacity_ == 0) {
        return;
    }
    if (const auto existing = cache_.find(record.id); existing != cache_.end()) {
        cacheOrder_.erase(existing->second);
        cache_.erase(existing);
    }
    cacheOrder_.push_front({record.id, record});
    cache_[record.id] = cacheOrder_.begin();
    if (cacheOrder_.size() > cacheCapacity_) {
        cache_.erase(cacheOrder_.back().first);
        cacheOrder_.pop_back();
    }
}

std::optional<Record> RecordIndex::cacheGet(const std::string& id) {
    const auto found = cache_.find(id);
    if (found == cache_.end()) {
        return std::nullopt;
    }
    cacheOrder_.splice(cacheOrder_.begin(), cacheOrder_, found->second);
    return found->second->second;
}

