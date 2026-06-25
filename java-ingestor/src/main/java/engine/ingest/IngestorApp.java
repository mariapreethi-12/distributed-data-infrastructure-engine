package engine.ingest;

import java.io.BufferedWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.UUID;

public class IngestorApp {
    public static void main(String[] args) throws Exception {
        if (args.length < 2) {
            System.err.println("usage: java-ingestor <input.csv> <output.jsonl> [rejected.csv]");
            System.exit(1);
        }

        CsvReader reader = new CsvReader();
        RecordValidator validator = new RecordValidator();
        String batchId = UUID.randomUUID().toString();
        int accepted = 0;
        int rejected = 0;
        Path rejectedPath = args.length >= 3 ? Path.of(args[2]) : Path.of(args[1] + ".rejected.csv");

        try (
                BufferedWriter writer = Files.newBufferedWriter(Path.of(args[1]));
                BufferedWriter rejectedWriter = Files.newBufferedWriter(rejectedPath)
        ) {
            rejectedWriter.write("batch_id,id,reason");
            rejectedWriter.newLine();
            for (var row : reader.read(Path.of(args[0]))) {
                try {
                    writer.write(validator.validate(row).toJsonLine());
                    writer.newLine();
                    accepted++;
                } catch (IllegalArgumentException ex) {
                    rejected++;
                    rejectedWriter.write(batchId + "," + row.getOrDefault("id", "") + "," + ex.getMessage());
                    rejectedWriter.newLine();
                    System.err.println("rejected row: " + ex.getMessage());
                }
            }
        }

        System.out.printf("batch_id=%s accepted=%d rejected=%d rejected_file=%s%n", batchId, accepted, rejected, rejectedPath);
    }
}
