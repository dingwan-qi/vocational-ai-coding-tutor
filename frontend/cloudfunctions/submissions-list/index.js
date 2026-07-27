// 模拟：提交历史
exports.main = async () => {
  const subs = [
    { id: 'sub_001', studentId: 'stu_001', taskId: 'task_001', taskType: 'algorithm', language: 'python', sourceCode: '', submitType: 'submit', status: 'ACCEPTED', score: 100, passedCount: 3, totalCount: 3, executionTime: 45, memoryUsage: 12.5, submittedAt: '2026-07-20T14:30:00' },
    { id: 'sub_002', studentId: 'stu_001', taskId: 'task_002', taskType: 'algorithm', language: 'python', sourceCode: '', submitType: 'submit', status: 'WRONG_ANSWER', score: 0, passedCount: 0, totalCount: 3, executionTime: 23, memoryUsage: 8.2, submittedAt: '2026-07-21T10:15:00' },
    { id: 'sub_003', studentId: 'stu_001', taskId: 'task_003', taskType: 'algorithm', language: 'java', sourceCode: '', submitType: 'submit', status: 'PARTIAL_ACCEPTED', score: 75, passedCount: 3, totalCount: 4, executionTime: 156, memoryUsage: 32.1, submittedAt: '2026-07-22T16:00:00' },
    { id: 'sub_004', studentId: 'stu_001', taskId: 'task_006', taskType: 'algorithm', language: 'python', sourceCode: '', submitType: 'run', status: 'COMPILE_ERROR', score: 0, passedCount: 0, totalCount: 5, submittedAt: '2026-07-23T09:30:00' },
  ];
  return {
    code: 200, message: 'success', timestamp: new Date().toISOString(),
    data: { items: subs, total: subs.length, page: 1, pageSize: 20 },
  };
};
