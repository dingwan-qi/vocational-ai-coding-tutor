// 模拟：提交详情 + 测评结果
exports.main = async (event) => {
  const id = event.path?.split('/').pop() || 'sub_001';
  if (event.path?.includes('/evaluation')) {
    return {
      code: 200, message: 'success', timestamp: new Date().toISOString(),
      data: {
        submissionId: id,
        evaluationStatus: 'PARTIAL_ACCEPTED',
        score: 75,
        passedCount: 3,
        totalCount: 4,
        executionTime: 156,
        memoryUsage: 32.1,
        errorLine: 12,
        errorMessage: 'Index 4 out of bounds for array of size 4',
        possibleErrorType: 'algorithm_logic_wrong',
        relatedKnowledgePoints: ['数组遍历', '边界条件'],
        testCaseResults: [
          { id: 'tcr_1', input: '121', expectedOutput: 'true', actualOutput: 'true', passed: true, isHidden: false },
          { id: 'tcr_2', input: '-121', expectedOutput: 'false', actualOutput: 'false', passed: true, isHidden: false },
          { id: 'tcr_3', input: '10', expectedOutput: 'false', actualOutput: 'false', passed: true, isHidden: true },
          { id: 'tcr_4', input: '0', expectedOutput: 'true', actualOutput: 'false', passed: false, isHidden: false },
        ],
      },
    };
  }
  // 提交详情
  return {
    code: 200, message: 'success', timestamp: new Date().toISOString(),
    data: { id, studentId: 'stu_001', taskId: 'task_003', taskType: 'algorithm', language: 'java', sourceCode: '', submitType: 'submit', status: 'PARTIAL_ACCEPTED', score: 75, passedCount: 3, totalCount: 4, executionTime: 156, memoryUsage: 32.1, submittedAt: '2026-07-22T16:00:00' },
  };
};
