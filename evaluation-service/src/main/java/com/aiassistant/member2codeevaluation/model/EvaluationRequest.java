package com.aiassistant.member2codeevaluation.model;

import com.fasterxml.jackson.annotation.JsonAlias;

import java.util.List;

public class EvaluationRequest {
    private String language;

    @JsonAlias({"sourceCode"})
    private String code;

    private String input;
    private String expectedOutput;
    private String actualOutput;

    @JsonAlias({"timeLimit"})
    private Long timeLimitMs;

    @JsonAlias({"memoryLimit"})
    private Integer memoryLimitMb;

    /**
     * Java/Python 使用 input + expectedOutput；SQL 使用 sqlSetup + expectedOutput。
     * SQL 请求也可使用别名 sqlTestCases，便于题目端表达多数据集。
     */
    @JsonAlias({"sqlTestCases"})
    private List<TestCase> testCases;

    /** 兼容旧版单数据集 SQL 请求。 */
    private String sqlSetup;
    private String expectedMethod;
    private String actualMethod;
    private Integer expectedStatus;
    private Integer actualStatus;

    public EvaluationRequest() {}

    public String getLanguage() { return language; }
    public void setLanguage(String language) { this.language = language; }
    public String getCode() { return code; }
    public void setCode(String code) { this.code = code; }
    public String getInput() { return input; }
    public void setInput(String input) { this.input = input; }
    public String getExpectedOutput() { return expectedOutput; }
    public void setExpectedOutput(String expectedOutput) { this.expectedOutput = expectedOutput; }
    public String getActualOutput() { return actualOutput; }
    public void setActualOutput(String actualOutput) { this.actualOutput = actualOutput; }
    public Long getTimeLimitMs() { return timeLimitMs; }
    public void setTimeLimitMs(Long timeLimitMs) { this.timeLimitMs = timeLimitMs; }
    public Integer getMemoryLimitMb() { return memoryLimitMb; }
    public void setMemoryLimitMb(Integer memoryLimitMb) { this.memoryLimitMb = memoryLimitMb; }
    public List<TestCase> getTestCases() { return testCases; }
    public void setTestCases(List<TestCase> testCases) { this.testCases = testCases; }
    public String getSqlSetup() { return sqlSetup; }
    public void setSqlSetup(String sqlSetup) { this.sqlSetup = sqlSetup; }
    public String getExpectedMethod() { return expectedMethod; }
    public void setExpectedMethod(String expectedMethod) { this.expectedMethod = expectedMethod; }
    public String getActualMethod() { return actualMethod; }
    public void setActualMethod(String actualMethod) { this.actualMethod = actualMethod; }
    public Integer getExpectedStatus() { return expectedStatus; }
    public void setExpectedStatus(Integer expectedStatus) { this.expectedStatus = expectedStatus; }
    public Integer getActualStatus() { return actualStatus; }
    public void setActualStatus(Integer actualStatus) { this.actualStatus = actualStatus; }

    public static class TestCase {
        @JsonAlias({"testCaseId"})
        private String caseId;

        /** 可选，用于前端展示“普通数据”“最小边界”等测试点名称。 */
        private String name;
        private String input;
        private String expectedOutput;

        /** SQL 测试点独立的建表和初始化数据。 */
        @JsonAlias({"setup", "initSql"})
        private String sqlSetup;

        @JsonAlias({"points", "weight"})
        private Integer score;

        @JsonAlias({"isHidden"})
        private Boolean hidden;

        /** SQL 查询在题目不要求顺序时可忽略结果行顺序。 */
        @JsonAlias({"unordered"})
        private Boolean ignoreRowOrder;

        public TestCase() {}

        public String getCaseId() { return caseId; }
        public void setCaseId(String caseId) { this.caseId = caseId; }
        public String getName() { return name; }
        public void setName(String name) { this.name = name; }
        public String getInput() { return input; }
        public void setInput(String input) { this.input = input; }
        public String getExpectedOutput() { return expectedOutput; }
        public void setExpectedOutput(String expectedOutput) { this.expectedOutput = expectedOutput; }
        public String getSqlSetup() { return sqlSetup; }
        public void setSqlSetup(String sqlSetup) { this.sqlSetup = sqlSetup; }
        public Integer getScore() { return score; }
        public void setScore(Integer score) { this.score = score; }
        public Boolean getHidden() { return hidden; }
        public void setHidden(Boolean hidden) { this.hidden = hidden; }
        public boolean isHidden() { return Boolean.TRUE.equals(hidden); }
        public Boolean getIgnoreRowOrder() { return ignoreRowOrder; }
        public void setIgnoreRowOrder(Boolean ignoreRowOrder) { this.ignoreRowOrder = ignoreRowOrder; }
        public boolean isIgnoreRowOrder() { return Boolean.TRUE.equals(ignoreRowOrder); }
    }
}
