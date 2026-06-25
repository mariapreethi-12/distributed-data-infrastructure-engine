package engine.ingest;

import java.time.Instant;
import java.time.format.DateTimeParseException;
import java.util.Map;
import java.util.Set;

public class RecordValidator {
    private static final Set<String> REGIONS = Set.of("west", "east", "central", "south");

    public Record validate(Map<String, String> row) {
        String id = required(row, "id");
        String category = required(row, "category").toLowerCase();
        String region = required(row, "region").toLowerCase();
        String sourceSystem = required(row, "source_system").toLowerCase();
        String title = required(row, "title");

        if (!REGIONS.contains(region)) {
            throw new IllegalArgumentException("unsupported region: " + region);
        }

        Instant eventTime;
        try {
            eventTime = Instant.parse(required(row, "event_time"));
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException("invalid event_time", ex);
        }

        double score;
        try {
            score = Double.parseDouble(required(row, "score"));
        } catch (NumberFormatException ex) {
            throw new IllegalArgumentException("invalid score", ex);
        }
        if (score < 0) {
            throw new IllegalArgumentException("score must be non-negative");
        }

        return new Record(id, category, region, sourceSystem, eventTime, score, title);
    }

    private static String required(Map<String, String> row, String field) {
        String value = row.get(field);
        if (value == null || value.isBlank()) {
            throw new IllegalArgumentException("missing field: " + field);
        }
        return value.trim();
    }
}

