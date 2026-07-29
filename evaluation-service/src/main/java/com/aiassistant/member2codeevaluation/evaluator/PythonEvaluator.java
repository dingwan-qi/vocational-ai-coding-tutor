package com.aiassistant.member2codeevaluation.evaluator;

import com.aiassistant.member2codeevaluation.execution.ProcessRunner;
import com.aiassistant.member2codeevaluation.execution.SourceSecurityValidator;
import com.aiassistant.member2codeevaluation.execution.TempDirectory;
import com.aiassistant.member2codeevaluation.execution.TestCaseScoring;
import com.aiassistant.member2codeevaluation.execution.WrongAnswerClassifier;
import com.aiassistant.member2codeevaluation.model.ErrorType;
import com.aiassistant.member2codeevaluation.model.EvaluationRequest;
import com.aiassistant.member2codeevaluation.model.EvaluationResult;
import org.springframework.stereotype.Component;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

@Component
public class PythonEvaluator {
    private static final long DEFAULT_TIME_LIMIT_MS = 3000;
    private static final int DEFAULT_MEMORY_MB = 128;
    private static final String SAFE_RUNNER = """
            import runpy
            import sys

            target = sys.argv[1]
            memory_bytes = int(sys.argv[2])
            cpu_seconds = int(sys.argv[3])

            try:
                import resource
                if hasattr(resource, 'RLIMIT_AS'):
                    resource.setrlimit(resource.RLIMIT_AS, (memory_bytes, memory_bytes))
                if hasattr(resource, 'RLIMIT_CPU'):
                    resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 1))
            except (ImportError, ValueError, OSError):
                pass

            runpy.run_path(target, run_name='__main__')
            """;

    public EvaluationResult evaluate(EvaluationRequest request) {
        String code = request.getCode();
        if (code == null || code.isBlank()) {
            return EvaluationResult.verdict("COMPILE_ERROR", ErrorType.COMPILE_ERROR, "Python代码不能为空");
        }

        Optional<String> securityIssue = SourceSecurityValidator.validatePython(code);
        if (securityIssue.isPresent()) {
            return EvaluationResult.verdict("SECURITY_VIOLATION", ErrorType.SECURITY_VIOLATION,
                    securityIssue.get());
        }

        long timeLimit = clamp(request.getTimeLimitMs(), 200, 10_000, DEFAULT_TIME_LIMIT_MS);
        int memoryMb = (int) clamp(
                request.getMemoryLimitMb() == null ? null : request.getMemoryLimitMb().longValue(),
                32, 512, DEFAULT_MEMORY_MB);
        List<EvaluationRequest.TestCase> cases = buildCases(request);

        try (TempDirectory temp = new TempDirectory("member2-python-")) {
            Path source = temp.path().resolve("main.py");
            Path runner = temp.path().resolve("safe_runner.py");
            Files.writeString(source, code, StandardCharsets.UTF_8);
            Files.writeString(runner, SAFE_RUNNER, StandardCharsets.UTF_8);

            ProcessRunner.Result compile = ProcessRunner.run(
                    List.of(resolvePython(), "-I", "-B", "-m", "py_compile", source.getFileName().toString()),
                    temp.path(), null, 10_000);
            if (compile.timedOut() || compile.exitCode() != 0) {
                EvaluationResult result = EvaluationResult.verdict(
                        "COMPILE_ERROR", ErrorType.COMPILE_ERROR,
                        compile.timedOut() ? "Python语法检查超时" : "Python语法检查失败");
                result.setCompileOutput(normalize(compile.stderr()));
                result.setTotalTestCases(cases.size());
                return result;
            }

            return runCases(request, cases, temp.path(), source.getFileName().toString(),
                    runner.getFileName().toString(), timeLimit, memoryMb);
        } catch (Exception e) {
            EvaluationResult result = EvaluationResult.verdict("SYSTEM_ERROR", ErrorType.SYSTEM_ERROR,
                    "Python测评服务异常：" + safeMessage(e));
            result.setStderr(e.getClass().getSimpleName());
            result.setTotalTestCases(cases.size());
            return result;
        }
    }

    private EvaluationResult runCases(EvaluationRequest request,
                                      List<EvaluationRequest.TestCase> cases,
                                      Path workDir,
                                      String sourceFile,
                                      String runnerFile,
                                      long timeLimit,
                                      int memoryMb) throws Exception {
        int[] weights = TestCaseScoring.weights(cases);
        EvaluationResult aggregate = EvaluationResult.accepted("全部测试用例通过");
        aggregate.setTotalTestCases(cases.size());

        int passed = 0;
        int earnedScore = 0;
        long totalTime = 0;
        Failure firstFailure = null;

        long memoryBytes = memoryMb * 1024L * 1024L;
        long cpuSeconds = Math.max(1, (timeLimit + 999) / 1000);

        for (int i = 0; i < cases.size(); i++) {
            EvaluationRequest.TestCase tc = cases.get(i);
            ProcessRunner.Result run = ProcessRunner.run(
                    List.of(resolvePython(), "-I", "-B", "-S", runnerFile, sourceFile,
                            Long.toString(memoryBytes), Long.toString(cpuSeconds)),
                    workDir, tc.getInput(), timeLimit);
            totalTime += run.elapsedMs();

            String actual = normalize(run.stdout());
            String expected = normalize(tc.getExpectedOutput());
            String verdict = verdict(run, tc, expected, actual);
            ErrorType errorType = errorFor(verdict, request.getCode());

            int caseEarned = "ACCEPTED".equals(verdict) ? weights[i] : 0;
            if (caseEarned > 0 || "ACCEPTED".equals(verdict)) {
                passed++;
                earnedScore += caseEarned;
            }

            EvaluationResult.TestCaseResult caseResult = new EvaluationResult.TestCaseResult(
                    i + 1,
                    verdict,
                    tc.isHidden() ? null : tc.getInput(),
                    tc.isHidden() ? null : tc.getExpectedOutput(),
                    tc.isHidden() ? null : actual,
                    tc.isHidden() ? null : normalize(run.stderr()),
                    run.elapsedMs(), weights[i], caseEarned, tc.isHidden());
            caseResult.setCaseId(tc.getCaseId());
            caseResult.setName(tc.getName());
            aggregate.addTestCaseResult(caseResult);

            if (!"ACCEPTED".equals(verdict) && firstFailure == null) {
                firstFailure = new Failure(i + 1, verdict, errorType,
                        tc.isHidden() ? null : tc.getExpectedOutput(),
                        tc.isHidden() ? null : actual,
                        tc.isHidden() ? null : normalize(run.stderr()),
                        tc.isHidden());
            }
        }

        aggregate.setPassedTestCases(passed);
        aggregate.setExecutionTimeMs(totalTime);
        aggregate.setScore(Math.max(0, Math.min(100, earnedScore)));

        if (firstFailure == null) {
            aggregate.setScore(100);
            setLastOutput(aggregate);
            return aggregate;
        }

        aggregate.setSuccess(false);
        aggregate.setStatus("FAILED");
        aggregate.setEvaluationStatus(passed > 0 ? "PARTIAL_ACCEPTED" : firstFailure.verdict());
        aggregate.setMessage(messageFor(firstFailure.verdict(), firstFailure.index(), firstFailure.hidden()));
        aggregate.setErrorType(firstFailure.errorType().getCode());
        aggregate.setExpectedOutput(firstFailure.expectedOutput());
        aggregate.setActualOutput(firstFailure.actualOutput());
        aggregate.setStderr(firstFailure.stderr());
        return aggregate;
    }

    private String verdict(ProcessRunner.Result run, EvaluationRequest.TestCase tc,
                           String expected, String actual) {
        if (run.timedOut()) return "TIME_LIMIT_EXCEEDED";
        if (run.exitCode() != 0) {
            return isMemoryFailure(run.stderr()) ? "MEMORY_LIMIT_EXCEEDED" : "RUNTIME_ERROR";
        }
        if (tc.getExpectedOutput() != null && !expected.equals(actual)) return "WRONG_ANSWER";
        return "ACCEPTED";
    }

    private List<EvaluationRequest.TestCase> buildCases(EvaluationRequest request) {
        if (request.getTestCases() != null && !request.getTestCases().isEmpty()) {
            return request.getTestCases();
        }
        EvaluationRequest.TestCase single = new EvaluationRequest.TestCase();
        single.setInput(request.getInput());
        single.setExpectedOutput(request.getExpectedOutput());
        single.setScore(100);
        List<EvaluationRequest.TestCase> list = new ArrayList<>();
        list.add(single);
        return list;
    }

    private String resolvePython() {
        String configured = System.getenv("PYTHON_COMMAND");
        if (configured != null && !configured.isBlank()) return configured;
        return System.getProperty("os.name", "").toLowerCase().contains("win") ? "python" : "python3";
    }

    private String normalize(String value) {
        if (value == null) return "";
        return value.replace("\r\n", "\n").replace('\r', '\n').stripTrailing();
    }

    private boolean isMemoryFailure(String stderr) {
        String value = stderr == null ? "" : stderr.toLowerCase();
        return value.contains("memoryerror") || value.contains("cannot allocate memory")
                || value.contains("killed");
    }

    private ErrorType errorFor(String verdict, String code) {
        return switch (verdict) {
            case "TIME_LIMIT_EXCEEDED" -> ErrorType.TIME_LIMIT_EXCEEDED;
            case "MEMORY_LIMIT_EXCEEDED" -> ErrorType.MEMORY_LIMIT_EXCEEDED;
            case "RUNTIME_ERROR" -> ErrorType.RUNTIME_ERROR;
            case "WRONG_ANSWER" -> WrongAnswerClassifier.classify("python", code);
            default -> ErrorType.ALGORITHM_LOGIC_WRONG;
        };
    }

    private String messageFor(String verdict, int index, boolean hidden) {
        String prefix = hidden ? "隐藏测试点" : "第" + index + "个测试用例";
        return switch (verdict) {
            case "TIME_LIMIT_EXCEEDED" -> prefix + "运行超时；其余测试用例已继续测评";
            case "MEMORY_LIMIT_EXCEEDED" -> prefix + "超过内存限制；其余测试用例已继续测评";
            case "RUNTIME_ERROR" -> prefix + "发生运行时错误；其余测试用例已继续测评";
            default -> prefix + "输出与预期不一致；其余测试用例已继续测评";
        };
    }

    private void setLastOutput(EvaluationResult aggregate) {
        if (aggregate.getTestCaseResults() == null || aggregate.getTestCaseResults().isEmpty()) return;
        for (int i = aggregate.getTestCaseResults().size() - 1; i >= 0; i--) {
            EvaluationResult.TestCaseResult result = aggregate.getTestCaseResults().get(i);
            if (!result.isHidden()) {
                aggregate.setActualOutput(result.getActualOutput());
                aggregate.setExpectedOutput(result.getExpectedOutput());
                return;
            }
        }
    }

    private long clamp(Long value, long min, long max, long fallback) {
        if (value == null) return fallback;
        return Math.max(min, Math.min(max, value));
    }

    private String safeMessage(Exception e) {
        return e.getMessage() == null ? e.getClass().getSimpleName() : e.getMessage();
    }

    private record Failure(int index, String verdict, ErrorType errorType,
                           String expectedOutput, String actualOutput, String stderr,
                           boolean hidden) {}
}
