package com.aiassistant.member2codeevaluation.execution;

import com.aiassistant.member2codeevaluation.model.EvaluationRequest;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

public final class TestCaseScoring {
    private TestCaseScoring() {}

    /**
     * 生成总和恒为100的测试用例权重。
     * - 全部未指定score：平均分配。
     * - 全部指定score：按给定比例归一化到100。
     * - 部分指定score且显式总分<=100：剩余分数平均分给未指定项。
     * - 显式总分>100：整体按比例归一化，未指定项记0分。
     */
    public static int[] weights(List<EvaluationRequest.TestCase> cases) {
        int size = cases == null ? 0 : cases.size();
        if (size == 0) return new int[0];

        int explicitTotal = 0;
        int explicitCount = 0;
        for (EvaluationRequest.TestCase tc : cases) {
            if (tc.getScore() != null && tc.getScore() > 0) {
                explicitTotal += tc.getScore();
                explicitCount++;
            }
        }

        double[] raw = new double[size];
        if (explicitCount == 0) {
            for (int i = 0; i < size; i++) raw[i] = 100.0 / size;
        } else if (explicitCount == size || explicitTotal > 100) {
            for (int i = 0; i < size; i++) {
                Integer score = cases.get(i).getScore();
                raw[i] = score == null || score <= 0 ? 0 : score * 100.0 / explicitTotal;
            }
        } else {
            int missing = size - explicitCount;
            double remainingEach = Math.max(0, 100 - explicitTotal) / (double) missing;
            for (int i = 0; i < size; i++) {
                Integer score = cases.get(i).getScore();
                raw[i] = score != null && score > 0 ? score : remainingEach;
            }
        }

        int[] result = new int[size];
        int assigned = 0;
        List<Fraction> fractions = new ArrayList<>();
        for (int i = 0; i < size; i++) {
            result[i] = (int) Math.floor(raw[i]);
            assigned += result[i];
            fractions.add(new Fraction(i, raw[i] - result[i]));
        }

        fractions.sort(Comparator.comparingDouble(Fraction::fraction).reversed()
                .thenComparingInt(Fraction::index));
        int remaining = 100 - assigned;
        for (int i = 0; i < remaining; i++) {
            result[fractions.get(i % fractions.size()).index()]++;
        }
        return result;
    }

    private record Fraction(int index, double fraction) {}
}
