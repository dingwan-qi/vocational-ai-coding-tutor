// 模拟：学习复盘
exports.main = async () => {
  return {
    code: 200, message: 'success', timestamp: new Date().toISOString(),
    data: {
      submissionId: 'sub_001',
      summary: '这道"两数之和"题目，你经过 2 次尝试最终通过了全部测试用例。第一次提交使用了暴力枚举 O(n²)，虽然正确但效率较低；第二次使用哈希表优化到 O(n)，说明你对数据结构的理解有了提升。',
      strengths: ['代码结构清晰', '变量命名规范', '能够主动优化算法复杂度'],
      weaknesses: ['最初遗漏了边界条件（空数组）', '对哈希表的 API 使用还不够熟练'],
      codeSuggestions: ['建议在函数开头添加输入参数的合法性检查', '哈希表的 key 可以使用数值而不是索引，进一步简化代码'],
      nextSteps: ['继续练习哈希表相关题目巩固', '尝试"三数之和"作为进阶练习'],
    },
  };
};
