package engine.ingest;

import org.junit.jupiter.api.Test;

import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class RecordValidatorTest {
    private final RecordValidator validator = new RecordValidator();

    @Test
    void validatesAndNormalizesRecords() {
        Record record = validator.validate(Map.of(
                "id", "rec-1",
                "category", "Payments",
                "region", "West",
                "source_system", "Billing",
                "event_time", "2026-06-01T10:00:00Z",
                "score", "91.2",
                "title", "Authorization latency"
        ));

        assertEquals("payments", record.category());
        assertEquals("west", record.region());
        assertEquals("billing", record.sourceSystem());
    }

    @Test
    void rejectsNegativeScores() {
        assertThrows(IllegalArgumentException.class, () -> validator.validate(Map.of(
                "id", "rec-1",
                "category", "payments",
                "region", "west",
                "source_system", "billing",
                "event_time", "2026-06-01T10:00:00Z",
                "score", "-1",
                "title", "Bad score"
        )));
    }
}

