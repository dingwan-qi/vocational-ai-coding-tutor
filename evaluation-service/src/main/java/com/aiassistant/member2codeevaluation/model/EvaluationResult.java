package com.aiassistant.member2codeevaluation.model;

public class EvaluationResult {

    private boolean success;
    private String status;
    private String errorType;
    private String message;
    private int line;
    private String expectedOutput;
    private String actualOutput;

    public EvaluationResult() {
    }

    public static EvaluationResult success(String message) {
        EvaluationResult result = new EvaluationResult();
        result.success = true;
        result.status = "PASSED";
        result.errorType = null;
        result.message = message;
        result.line = 0;
        return result;
    }

    public static EvaluationResult failure(ErrorType errorType, String message, int line) {
        EvaluationResult result = new EvaluationResult();
        result.success = false;
        result.status = "FAILED";
        result.errorType = errorType.getCode();
        result.message = message;
        result.line = line;
        return result;
    }

    public boolean isSuccess() {
        return success;
    }

    public void setSuccess(boolean success) {
        this.success = success;
    }

    public String getStatus() {
        return status;
    }

    public void setStatus(String status) {
        this.status = status;
    }

    public String getErrorType() {
        return errorType;
    }

    public void setErrorType(String errorType) {
        this.errorType = errorType;
    }

    public String getMessage() {
        return message;
    }

    public void setMessage(String message) {
        this.message = message;
    }

    public int getLine() {
        return line;
    }

    public void setLine(int line) {
        this.line = line;
    }

    public String getExpectedOutput() {
        return expectedOutput;
    }

    public void setExpectedOutput(String expectedOutput) {
        this.expectedOutput = expectedOutput;
    }

    public String getActualOutput() {
        return actualOutput;
    }

    public void setActualOutput(String actualOutput) {
        this.actualOutput = actualOutput;
    }
}

