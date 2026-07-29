package com.aiassistant.member2codeevaluation.model;

import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.ArrayList;
import java.util.List;

public class EvaluationResult {
    private boolean success;
    private String status;
    private String evaluationStatus;
    private int score;
    private String errorType;
    private String message;
    private int line;
    private String expectedOutput;
    private String actualOutput;
    private String compileOutput;
    private String stderr;
    private long executionTimeMs;
    private Double memoryMb;
    private int passedTestCases;
    private int totalTestCases;
    private List<TestCaseResult> testCaseResults;

    public EvaluationResult() {}

    public static EvaluationResult accepted(String message) {
        EvaluationResult r = new EvaluationResult();
        r.success = true;
        r.status = "PASSED";
        r.evaluationStatus = "ACCEPTED";
        r.score = 100;
        r.message = message;
        r.line = 0;
        return r;
    }

    public static EvaluationResult verdict(String verdict, ErrorType type, String message) {
        EvaluationResult r = new EvaluationResult();
        r.success = "ACCEPTED".equals(verdict);
        r.status = r.success ? "PASSED" : "FAILED";
        r.evaluationStatus = verdict;
        r.score = r.success ? 100 : 0;
        r.errorType = type == null ? null : type.getCode();
        r.message = message;
        r.line = 0;
        return r;
    }

    public static EvaluationResult success(String message) { return accepted(message); }

    public static EvaluationResult failure(ErrorType type, String message, int line) {
        EvaluationResult r = verdict("WRONG_ANSWER", type, message);
        r.line = line;
        return r;
    }

    public void addTestCaseResult(TestCaseResult value) {
        if (testCaseResults == null) testCaseResults = new ArrayList<>();
        testCaseResults.add(value);
    }

    public boolean isSuccess() { return success; }
    public void setSuccess(boolean success) { this.success = success; }
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }
    public String getEvaluationStatus() { return evaluationStatus; }
    public void setEvaluationStatus(String evaluationStatus) { this.evaluationStatus = evaluationStatus; }
    public int getScore() { return score; }
    public void setScore(int score) { this.score = score; }
    public String getErrorType() { return errorType; }
    public void setErrorType(String errorType) { this.errorType = errorType; }
    public String getMessage() { return message; }
    public void setMessage(String message) { this.message = message; }
    public int getLine() { return line; }
    public void setLine(int line) { this.line = line; }
    public String getExpectedOutput() { return expectedOutput; }
    public void setExpectedOutput(String expectedOutput) { this.expectedOutput = expectedOutput; }
    public String getActualOutput() { return actualOutput; }
    public void setActualOutput(String actualOutput) { this.actualOutput = actualOutput; }
    public String getCompileOutput() { return compileOutput; }
    public void setCompileOutput(String compileOutput) { this.compileOutput = compileOutput; }
    public String getStderr() { return stderr; }
    public void setStderr(String stderr) { this.stderr = stderr; }
    public long getExecutionTimeMs() { return executionTimeMs; }
    public void setExecutionTimeMs(long executionTimeMs) { this.executionTimeMs = executionTimeMs; }
    public Double getMemoryMb() { return memoryMb; }
    public void setMemoryMb(Double memoryMb) { this.memoryMb = memoryMb; }
    public int getPassedTestCases() { return passedTestCases; }
    public void setPassedTestCases(int passedTestCases) { this.passedTestCases = passedTestCases; }
    public int getTotalTestCases() { return totalTestCases; }
    public void setTotalTestCases(int totalTestCases) { this.totalTestCases = totalTestCases; }
    public List<TestCaseResult> getTestCaseResults() { return testCaseResults; }
    public void setTestCaseResults(List<TestCaseResult> testCaseResults) { this.testCaseResults = testCaseResults; }

    /* 兼容业务后端旧字段，统一接口迁移期间同时输出两套名称。 */
    @JsonProperty("passedCount")
    public int getPassedCount() { return passedTestCases; }

    @JsonProperty("totalCount")
    public int getTotalCount() { return totalTestCases; }

    @JsonProperty("executionTime")
    public long getExecutionTime() { return executionTimeMs; }

    @JsonProperty("memoryUsage")
    public Double getMemoryUsage() { return memoryMb; }

    @JsonProperty("possibleErrorType")
    public String getPossibleErrorType() { return errorType; }

    @JsonProperty("errorMessage")
    public String getErrorMessage() {
        return success ? "" : message;
    }

    @JsonProperty("errorLine")
    public int getErrorLine() { return line; }

    public static class TestCaseResult {
        private int index;
        private String caseId;
        private String name;
        private String status;
        private String input;
        private String expectedOutput;
        private String actualOutput;
        private String stderr;
        private long executionTimeMs;
        private int score;
        private int earnedScore;
        private boolean hidden;

        public TestCaseResult() {}

        public TestCaseResult(int index, String status, String input, String expectedOutput,
                              String actualOutput, String stderr, long executionTimeMs) {
            this(index, status, input, expectedOutput, actualOutput, stderr, executionTimeMs, 0, 0, false);
        }

        public TestCaseResult(int index, String status, String input, String expectedOutput,
                              String actualOutput, String stderr, long executionTimeMs,
                              int score, int earnedScore, boolean hidden) {
            this.index = index;
            this.status = status;
            this.input = input;
            this.expectedOutput = expectedOutput;
            this.actualOutput = actualOutput;
            this.stderr = stderr;
            this.executionTimeMs = executionTimeMs;
            this.score = score;
            this.earnedScore = earnedScore;
            this.hidden = hidden;
        }

        public int getIndex() { return index; }
        public void setIndex(int index) { this.index = index; }
        public String getCaseId() {
            if (caseId != null && !caseId.isBlank()) return caseId;
            return String.format("case_%03d", index);
        }
        public void setCaseId(String caseId) { this.caseId = caseId; }
        public String getName() { return name; }
        public void setName(String name) { this.name = name; }
        public String getStatus() { return status; }
        public void setStatus(String status) { this.status = status; }
        public String getInput() { return input; }
        public void setInput(String input) { this.input = input; }
        public String getExpectedOutput() { return expectedOutput; }
        public void setExpectedOutput(String expectedOutput) { this.expectedOutput = expectedOutput; }
        public String getActualOutput() { return actualOutput; }
        public void setActualOutput(String actualOutput) { this.actualOutput = actualOutput; }
        public String getStderr() { return stderr; }
        public void setStderr(String stderr) { this.stderr = stderr; }
        public long getExecutionTimeMs() { return executionTimeMs; }
        public void setExecutionTimeMs(long executionTimeMs) { this.executionTimeMs = executionTimeMs; }
        public int getScore() { return score; }
        public void setScore(int score) { this.score = score; }
        public int getEarnedScore() { return earnedScore; }
        public void setEarnedScore(int earnedScore) { this.earnedScore = earnedScore; }
        public boolean isHidden() { return hidden; }
        @JsonProperty("isHidden")
        public boolean getIsHidden() { return hidden; }
        public void setHidden(boolean hidden) { this.hidden = hidden; }
    }
}
