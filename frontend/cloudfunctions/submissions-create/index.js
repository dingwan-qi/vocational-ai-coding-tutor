// 模拟：提交代码
exports.main = async () => {
  const subId = 'sub_' + Date.now().toString(36);
  return {
    code: 200, message: 'success', timestamp: new Date().toISOString(),
    data: {
      id: subId,
      studentId: 'stu_001',
      taskId: 'task_001',
      taskType: 'algorithm',
      language: 'python',
      sourceCode: '',
      submitType: 'submit',
      status: 'RUNNING',
      score: 0,
      passedCount: 0,
      totalCount: 3,
      submittedAt: new Date().toISOString(),
    },
  };
};
