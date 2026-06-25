#include "RecordIndex.h"

#include <cassert>

int main() {
    RecordIndex index(2);
    index.add({"rec-1", "payments", "west", "billing", "2026-06-01T10:00:00Z", 90.0, "Card latency spike"});
    index.add({"rec-2", "orders", "east", "checkout", "2026-06-01T10:01:00Z", 72.0, "Cart conversion recovery"});
    index.add({"rec-3", "payments", "west", "billing", "2026-06-01T10:02:00Z", 95.0, "Fraud scoring refresh"});

    assert(index.size() == 3);
    assert(index.getById("rec-1")->category == "payments");
    assert(index.filter("west", "payments").size() == 2);
    assert(index.search("fraud").front().id == "rec-3");
    assert(index.topK(2).front().id == "rec-3");
    assert(index.reachableSources("billing").size() >= 3);
    assert(!index.getById("missing").has_value());
    return 0;
}

