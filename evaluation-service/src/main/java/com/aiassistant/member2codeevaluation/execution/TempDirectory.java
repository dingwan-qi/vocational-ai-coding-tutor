package com.aiassistant.member2codeevaluation.execution;

import java.io.IOException;
import java.nio.file.*;
import java.util.Comparator;

public final class TempDirectory implements AutoCloseable {
    private final Path path;
    public TempDirectory(String prefix) throws IOException { this.path = Files.createTempDirectory(prefix); }
    public Path path() { return path; }
    @Override public void close() {
        try (var stream = Files.walk(path)) {
            stream.sorted(Comparator.reverseOrder()).forEach(p -> {
                try { Files.deleteIfExists(p); } catch (IOException ignored) {}
            });
        } catch (IOException ignored) {}
    }
}
