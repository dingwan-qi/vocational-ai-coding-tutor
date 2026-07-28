package com.aiassistant.member2codeevaluation.execution;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import java.util.concurrent.*;

public final class ProcessRunner {
    private static final int MAX_CAPTURE_BYTES = 1024 * 1024;
    private ProcessRunner() {}

    public static Result run(List<String> command, Path workDir, String stdin, long timeoutMs)
            throws IOException, InterruptedException {
        ProcessBuilder builder = new ProcessBuilder(command);
        builder.directory(workDir.toFile());
        sanitizeEnvironment(builder.environment(), workDir);
        Process process = builder.start();

        ExecutorService ioPool = Executors.newFixedThreadPool(2);
        Future<CapturedText> stdoutFuture = ioPool.submit(() -> readLimited(process.getInputStream()));
        Future<CapturedText> stderrFuture = ioPool.submit(() -> readLimited(process.getErrorStream()));

        if (stdin != null) {
            try (OutputStream output = process.getOutputStream()) {
                output.write(stdin.getBytes(StandardCharsets.UTF_8));
                output.flush();
            }
        } else {
            process.getOutputStream().close();
        }

        long start = System.nanoTime();
        boolean finished = process.waitFor(timeoutMs, TimeUnit.MILLISECONDS);
        long elapsedMs = TimeUnit.NANOSECONDS.toMillis(System.nanoTime() - start);

        if (!finished) {
            killProcessTree(process);
            process.waitFor(2, TimeUnit.SECONDS);
        }

        CapturedText stdout = getFuture(stdoutFuture);
        CapturedText stderr = getFuture(stderrFuture);
        ioPool.shutdownNow();

        return new Result(
                finished ? process.exitValue() : -1,
                stdout.text(),
                stderr.text(),
                elapsedMs,
                !finished,
                stdout.truncated(),
                stderr.truncated()
        );
    }

    private static void sanitizeEnvironment(Map<String, String> target, Path workDir) {
        Map<String, String> inherited = System.getenv();
        target.clear();
        copyIfPresent(inherited, target, "PATH");
        copyIfPresent(inherited, target, "Path");
        copyIfPresent(inherited, target, "SystemRoot");
        copyIfPresent(inherited, target, "WINDIR");
        copyIfPresent(inherited, target, "COMSPEC");
        copyIfPresent(inherited, target, "PATHEXT");
        copyIfPresent(inherited, target, "LANG");
        copyIfPresent(inherited, target, "LC_ALL");
        target.put("HOME", workDir.toString());
        target.put("USERPROFILE", workDir.toString());
        target.put("TEMP", workDir.toString());
        target.put("TMP", workDir.toString());
        target.put("TMPDIR", workDir.toString());
        target.put("PYTHONNOUSERSITE", "1");
        target.put("PYTHONDONTWRITEBYTECODE", "1");
    }

    private static void copyIfPresent(Map<String, String> source, Map<String, String> target, String key) {
        String value = source.get(key);
        if (value != null && !value.isBlank()) target.put(key, value);
    }

    private static void killProcessTree(Process process) {
        ProcessHandle handle = process.toHandle();
        handle.descendants().forEach(child -> {
            try { child.destroyForcibly(); } catch (Exception ignored) {}
        });
        try { handle.destroyForcibly(); } catch (Exception ignored) {}
    }

    private static CapturedText readLimited(InputStream input) throws IOException {
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        byte[] buffer = new byte[8192];
        int captured = 0;
        boolean truncated = false;
        int read;
        while ((read = input.read(buffer)) != -1) {
            int remaining = MAX_CAPTURE_BYTES - captured;
            if (remaining > 0) {
                int count = Math.min(read, remaining);
                out.write(buffer, 0, count);
                captured += count;
                if (count < read) truncated = true;
            } else {
                truncated = true;
            }
        }
        String text = out.toString(StandardCharsets.UTF_8);
        if (truncated) text += "\n[output truncated]";
        return new CapturedText(text, truncated);
    }

    private static CapturedText getFuture(Future<CapturedText> future) {
        try {
            return future.get(3, TimeUnit.SECONDS);
        } catch (Exception e) {
            future.cancel(true);
            return new CapturedText("[failed to capture process output: " + e.getMessage() + "]", false);
        }
    }

    private record CapturedText(String text, boolean truncated) {}

    public record Result(int exitCode, String stdout, String stderr, long elapsedMs,
                         boolean timedOut, boolean stdoutTruncated, boolean stderrTruncated) {}
}
