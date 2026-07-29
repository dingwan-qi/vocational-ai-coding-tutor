package com.aiassistant.member2codeevaluation.evaluator;

import com.aiassistant.member2codeevaluation.model.EvaluationRequest;
import com.aiassistant.member2codeevaluation.model.EvaluationResult;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

class EvaluatorRegressionTest {

    @Test
    void javaRunsAllCasesAndUsesWeights() {
        EvaluationRequest request = new EvaluationRequest();
        request.setCode("""
                public class Main {
                    public static void main(String[] args) {
                        java.util.Scanner scanner = new java.util.Scanner(System.in);
                        int n = scanner.nextInt();
                        if (n == 10) System.out.println("wrong");
                        else System.out.println(15);
                    }
                }
                """);
        request.setTestCases(List.of(
                testCase("普通输入", "10\n", "55", 60, false),
                testCase("隐藏边界", "5\n", "15", 40, true)
        ));

        EvaluationResult result = new JavaEvaluator().evaluate(request);

        assertEquals("PARTIAL_ACCEPTED", result.getEvaluationStatus());
        assertEquals(40, result.getScore());
        assertEquals(1, result.getPassedTestCases());
        assertEquals(2, result.getTestCaseResults().size());
        assertNull(result.getTestCaseResults().get(1).getInput());
        assertNull(result.getTestCaseResults().get(1).getExpectedOutput());
    }

    @Test
    void pythonRunsAllCasesAndClassifiesBoundaryError() {
        EvaluationRequest request = new EvaluationRequest();
        request.setCode("n=int(input())\nprint(sum(range(1,n)))");
        request.setTestCases(List.of(
                testCase("样例", "10\n", "55", 50, false),
                testCase("最小边界", "1\n", "0", 50, true)
        ));

        EvaluationResult result = new PythonEvaluator().evaluate(request);

        assertEquals("PARTIAL_ACCEPTED", result.getEvaluationStatus());
        assertEquals("LOOP_BOUNDARY_ERROR", result.getErrorType());
        assertEquals(50, result.getScore());
        assertEquals(2, result.getTestCaseResults().size());
        assertNull(result.getTestCaseResults().get(1).getActualOutput());
    }

    @Test
    void pythonBlocksDangerousSystemAccess() {
        EvaluationRequest request = new EvaluationRequest();
        request.setCode("import os\nprint(os.listdir('.'))");

        EvaluationResult result = new PythonEvaluator().evaluate(request);

        assertEquals("SECURITY_VIOLATION", result.getEvaluationStatus());
        assertEquals("SECURITY_VIOLATION", result.getErrorType());
    }

    @Test
    void sqlRunsIndependentDatasetsAndCalculatesPartialScore() {
        EvaluationRequest request = new EvaluationRequest();
        request.setCode("SELECT name FROM student WHERE score >= 80 ORDER BY id");
        request.setTestCases(List.of(
                sqlCase("普通数据", """
                        CREATE TABLE student(id INT, name VARCHAR(20), score INT);
                        INSERT INTO student VALUES(1,'A',90),(2,'B',80),(3,'C',70);
                        """, "A\nB", 40, false),
                sqlCase("无人满足", """
                        CREATE TABLE student(id INT, name VARCHAR(20), score INT);
                        INSERT INTO student VALUES(1,'D',60),(2,'E',70);
                        """, "", 30, true),
                sqlCase("边界值", """
                        CREATE TABLE student(id INT, name VARCHAR(20), score INT);
                        INSERT INTO student VALUES(1,'F',79),(2,'G',80);
                        """, "wrong", 30, true)
        ));

        EvaluationResult result = new SqlEvaluator().evaluate(request);

        assertEquals("PARTIAL_ACCEPTED", result.getEvaluationStatus());
        assertEquals(70, result.getScore());
        assertEquals(2, result.getPassedTestCases());
        assertEquals(3, result.getTotalTestCases());
        assertEquals(3, result.getTestCaseResults().size());
        assertNull(result.getTestCaseResults().get(2).getExpectedOutput());
    }

    private EvaluationRequest.TestCase testCase(String name, String input, String expectedOutput,
                                                 int score, boolean hidden) {
        EvaluationRequest.TestCase testCase = new EvaluationRequest.TestCase();
        testCase.setName(name);
        testCase.setInput(input);
        testCase.setExpectedOutput(expectedOutput);
        testCase.setScore(score);
        testCase.setHidden(hidden);
        return testCase;
    }

    private EvaluationRequest.TestCase sqlCase(String name, String setup, String expectedOutput,
                                                int score, boolean hidden) {
        EvaluationRequest.TestCase testCase = new EvaluationRequest.TestCase();
        testCase.setName(name);
        testCase.setSqlSetup(setup);
        testCase.setExpectedOutput(expectedOutput);
        testCase.setScore(score);
        testCase.setHidden(hidden);
        return testCase;
    }
}
