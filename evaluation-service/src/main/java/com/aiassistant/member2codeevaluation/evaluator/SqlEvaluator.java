package com.aiassistant.member2codeevaluation.evaluator;

import com.aiassistant.member2codeevaluation.execution.TestCaseScoring;
import com.aiassistant.member2codeevaluation.model.ErrorType;
import com.aiassistant.member2codeevaluation.model.EvaluationRequest;
import com.aiassistant.member2codeevaluation.model.EvaluationResult;
import org.springframework.stereotype.Component;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.ResultSetMetaData;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.UUID;

@Component
public class SqlEvaluator {
    private static final int MAX_TEST_CASES = 50;
    private static final String DEFAULT_SETUP = """
            CREATE TABLE students(id INT PRIMARY KEY, name VARCHAR(50), score INT, department VARCHAR(50));
            INSERT INTO students VALUES (1, 'Alice', 90, 'CS');
            INSERT INTO students VALUES (2, 'Bob', 80, 'CS');
            INSERT INTO students VALUES (3, 'Carol', 70, 'EE');
            """;

    public EvaluationResult evaluate(EvaluationRequest request) {
        String sql = request.getCode();
        if (sql == null || sql.isBlank()) {
            return EvaluationResult.verdict("COMPILE_ERROR", ErrorType.SQL_KEYWORD_ERROR, "SQL语句不能为空");
        }

        List<EvaluationRequest.TestCase> cases = buildCases(request);
        if (cases.size() > MAX_TEST_CASES) {
            EvaluationResult result = EvaluationResult.verdict("SYSTEM_ERROR", ErrorType.SYSTEM_ERROR,
                    "测试点数量不能超过" + MAX_TEST_CASES + "个");
            result.setTotalTestCases(cases.size());
            return result;
        }

        int[] weights = TestCaseScoring.weights(cases);
        EvaluationResult aggregate = EvaluationResult.accepted("全部SQL数据集通过");
        aggregate.setTotalTestCases(cases.size());

        int passed = 0;
        int earnedScore = 0;
        long totalTime = 0;
        Failure firstFailure = null;
        int queryTimeoutSeconds = (int) Math.max(1, Math.min(10,
                ((request.getTimeLimitMs() == null ? 5000L : request.getTimeLimitMs()) + 999) / 1000));

        for (int i = 0; i < cases.size(); i++) {
            EvaluationRequest.TestCase tc = cases.get(i);
            long caseStart = System.nanoTime();
            String actual = null;
            String stderr = null;
            String verdict;
            ErrorType errorType;

            String dbName = "judge_" + UUID.randomUUID().toString().replace("-", "");
            String url = "jdbc:h2:mem:" + dbName + ";MODE=MySQL;DATABASE_TO_UPPER=false;DB_CLOSE_DELAY=-1";
            String setup = firstNonBlank(tc.getSqlSetup(), request.getSqlSetup(), DEFAULT_SETUP);

            try (Connection connection = DriverManager.getConnection(url, "sa", "")) {
                executeScript(connection, setup);
                actual = executeSubmission(connection, sql, queryTimeoutSeconds);
                if (tc.getExpectedOutput() != null
                        && !outputsEqual(tc.getExpectedOutput(), actual, tc.isIgnoreRowOrder())) {
                    verdict = "WRONG_ANSWER";
                    errorType = ErrorType.ALGORITHM_LOGIC_WRONG;
                } else {
                    verdict = "ACCEPTED";
                    errorType = null;
                }
            } catch (SQLException e) {
                verdict = "RUNTIME_ERROR";
                errorType = ErrorType.SQL_KEYWORD_ERROR;
                stderr = cleanSqlMessage(e.getMessage());
            } catch (Exception e) {
                verdict = "SYSTEM_ERROR";
                errorType = ErrorType.SYSTEM_ERROR;
                stderr = e.getClass().getSimpleName() + ": " + safeMessage(e);
            }

            long elapsed = (System.nanoTime() - caseStart) / 1_000_000;
            totalTime += elapsed;
            int caseEarned = "ACCEPTED".equals(verdict) ? weights[i] : 0;
            if ("ACCEPTED".equals(verdict)) {
                passed++;
                earnedScore += caseEarned;
            }

            EvaluationResult.TestCaseResult caseResult = new EvaluationResult.TestCaseResult(
                    i + 1,
                    verdict,
                    null,
                    tc.isHidden() ? null : tc.getExpectedOutput(),
                    tc.isHidden() ? null : actual,
                    tc.isHidden() ? null : stderr,
                    elapsed,
                    weights[i],
                    caseEarned,
                    tc.isHidden());
            caseResult.setCaseId(tc.getCaseId());
            caseResult.setName(tc.getName());
            aggregate.addTestCaseResult(caseResult);

            if (!"ACCEPTED".equals(verdict) && firstFailure == null) {
                firstFailure = new Failure(i + 1, verdict, errorType,
                        tc.isHidden() ? null : tc.getExpectedOutput(),
                        tc.isHidden() ? null : actual,
                        tc.isHidden() ? null : stderr,
                        tc.isHidden());
            }
        }

        aggregate.setPassedTestCases(passed);
        aggregate.setExecutionTimeMs(totalTime);
        aggregate.setScore(Math.max(0, Math.min(100, earnedScore)));

        if (firstFailure == null) {
            aggregate.setScore(100);
            setLastVisibleOutput(aggregate);
            return aggregate;
        }

        aggregate.setSuccess(false);
        aggregate.setStatus("FAILED");
        aggregate.setEvaluationStatus(passed > 0 ? "PARTIAL_ACCEPTED" : firstFailure.verdict());
        aggregate.setErrorType(firstFailure.errorType() == null ? null : firstFailure.errorType().getCode());
        aggregate.setMessage(messageFor(firstFailure));
        aggregate.setExpectedOutput(firstFailure.expectedOutput());
        aggregate.setActualOutput(firstFailure.actualOutput());
        aggregate.setStderr(firstFailure.stderr());
        return aggregate;
    }

    private List<EvaluationRequest.TestCase> buildCases(EvaluationRequest request) {
        if (request.getTestCases() != null && !request.getTestCases().isEmpty()) {
            return request.getTestCases();
        }
        EvaluationRequest.TestCase single = new EvaluationRequest.TestCase();
        single.setName("默认数据集");
        single.setSqlSetup(request.getSqlSetup());
        single.setExpectedOutput(request.getExpectedOutput());
        single.setScore(100);
        return List.of(single);
    }

    private void executeScript(Connection connection, String script) throws SQLException {
        for (String statement : splitStatements(script)) {
            if (!statement.isBlank()) {
                try (Statement s = connection.createStatement()) {
                    s.execute(statement);
                }
            }
        }
    }

    private String executeSubmission(Connection connection, String sql, int queryTimeoutSeconds)
            throws SQLException {
        List<String> statements = splitStatements(sql);
        String lastResult = "";
        for (String statementText : statements) {
            if (statementText.isBlank()) continue;
            try (Statement statement = connection.createStatement()) {
                statement.setQueryTimeout(queryTimeoutSeconds);
                boolean hasResultSet = statement.execute(statementText);
                if (hasResultSet) {
                    try (ResultSet rs = statement.getResultSet()) {
                        lastResult = formatResultSet(rs);
                    }
                } else {
                    lastResult = "UPDATE_COUNT=" + statement.getUpdateCount();
                }
            }
        }
        return lastResult;
    }

    private String formatResultSet(ResultSet rs) throws SQLException {
        ResultSetMetaData md = rs.getMetaData();
        int columns = md.getColumnCount();
        StringBuilder out = new StringBuilder();
        while (rs.next()) {
            for (int i = 1; i <= columns; i++) {
                if (i > 1) out.append('\t');
                Object value = rs.getObject(i);
                out.append(value == null ? "NULL" : value);
            }
            out.append('\n');
        }
        return out.toString().stripTrailing();
    }

    private List<String> splitStatements(String script) {
        List<String> parts = new ArrayList<>();
        if (script == null || script.isBlank()) return parts;
        StringBuilder current = new StringBuilder();
        boolean single = false;
        boolean doub = false;
        for (int i = 0; i < script.length(); i++) {
            char c = script.charAt(i);
            if (c == '\'' && !doub) single = !single;
            else if (c == '"' && !single) doub = !doub;
            if (c == ';' && !single && !doub) {
                parts.add(current.toString().trim());
                current.setLength(0);
            } else {
                current.append(c);
            }
        }
        if (!current.toString().isBlank()) parts.add(current.toString().trim());
        return parts;
    }

    private boolean outputsEqual(String expected, String actual, boolean ignoreRowOrder) {
        if (!ignoreRowOrder) return normalize(expected).equals(normalize(actual));
        String[] expectedRows = rows(expected);
        String[] actualRows = rows(actual);
        Arrays.sort(expectedRows);
        Arrays.sort(actualRows);
        return Arrays.equals(expectedRows, actualRows);
    }

    private String[] rows(String value) {
        String normalized = normalize(value);
        if (normalized.isBlank()) return new String[0];
        return normalized.lines().map(String::stripTrailing).toArray(String[]::new);
    }

    private String normalize(String value) {
        if (value == null) return "";
        return value.replace("\r\n", "\n").replace('\r', '\n').stripTrailing();
    }

    private String firstNonBlank(String... values) {
        for (String value : values) {
            if (value != null && !value.isBlank()) return value;
        }
        return "";
    }

    private String cleanSqlMessage(String value) {
        if (value == null) return "未知SQL错误";
        int marker = value.indexOf("; SQL statement:");
        return (marker >= 0 ? value.substring(0, marker) : value)
                .replaceAll("\\s+", " ").trim();
    }

    private String messageFor(Failure failure) {
        String prefix = failure.hidden() ? "隐藏测试点" : "第" + failure.index() + "个测试点";
        return switch (failure.verdict()) {
            case "RUNTIME_ERROR" -> prefix + "SQL执行失败；其余数据集已继续测评";
            case "SYSTEM_ERROR" -> prefix + "测评异常；其余数据集已继续测评";
            default -> prefix + "查询结果与预期不一致；其余数据集已继续测评";
        };
    }

    private void setLastVisibleOutput(EvaluationResult aggregate) {
        if (aggregate.getTestCaseResults() == null) return;
        for (int i = aggregate.getTestCaseResults().size() - 1; i >= 0; i--) {
            EvaluationResult.TestCaseResult result = aggregate.getTestCaseResults().get(i);
            if (!result.isHidden()) {
                aggregate.setExpectedOutput(result.getExpectedOutput());
                aggregate.setActualOutput(result.getActualOutput());
                return;
            }
        }
    }

    private String safeMessage(Exception e) {
        return e.getMessage() == null ? e.getClass().getSimpleName() : e.getMessage();
    }

    private record Failure(int index, String verdict, ErrorType errorType,
                           String expectedOutput, String actualOutput, String stderr,
                           boolean hidden) {}
}
