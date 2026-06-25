package engine.ingest;

import java.io.BufferedWriter;
import java.nio.file.Files;
import java.nio.file.Path;

public class IngestorApp {
    public static void main(String[] args) throws Exception {
        if (args.length < 2) {
            System.err.println("usage: java-ingestor <input.csv> <output.jsonl>");
            System.exit(1);
        }

        CsvReader reader = new CsvReader();
        RecordValidator validator = new RecordValidator();
        int accepted = 0;
        int rejected = 0;

        try (BufferedWriter writer = Files.newBufferedWriter(Path.of(args[1]))) {
            for (var row : reader.read(Path.of(args[0]))) {
                try {
                    writer.write(validator.validate(row).toJsonLine());
                    writer.newLine();
                    accepted++;
                } catch (IllegalArgumentException ex) {
                    rejected++;
                    System.err.println("rejected row: " + ex.getMessage());
                }
            }
        }

        System.out.printf("accepted=%d rejected=%d%n", accepted, rejected);
    }
}

