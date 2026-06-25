package engine.ingest;

import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;

public record Record(
        String id,
        String category,
        String region,
        String sourceSystem,
        Instant eventTime,
        double score,
        String title
) {
    public String toJsonLine() {
        Map<String, String> fields = new LinkedHashMap<>();
        fields.put("id", id);
        fields.put("category", category);
        fields.put("region", region);
        fields.put("source_system", sourceSystem);
        fields.put("event_time", eventTime.toString());
        fields.put("title", title);

        StringBuilder json = new StringBuilder("{");
        boolean first = true;
        for (Map.Entry<String, String> entry : fields.entrySet()) {
            if (!first) {
                json.append(",");
            }
            json.append("\"").append(entry.getKey()).append("\":\"")
                    .append(escape(entry.getValue())).append("\"");
            first = false;
        }
        json.append(",\"score\":").append(score);
        json.append(",\"payload\":{\"ingested_by\":\"java-ingestor\"}}");
        return json.toString();
    }

    private static String escape(String value) {
        return value.replace("\\", "\\\\").replace("\"", "\\\"");
    }
}

