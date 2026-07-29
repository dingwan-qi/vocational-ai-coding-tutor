// 模拟：AI 诊断（成员五字段标准对齐）
exports.main = async () => {
  return {
    code: 200, message: 'success', timestamp: new Date().toISOString(),
    data: {
      id: 'diag_' + Date.now().toString(36),
      submissionId: 'sub_001',
      diagnosis: '你的代码整体思路正确，但在处理边界条件时存在小问题。当数组中没有满足条件的两个数时，你的代码没有返回合适的值。',
      errorType: 'algorithm_logic_wrong',
      knowledgePoints: [
        { knowledgePointId: 'kp_array', knowledgePointName: '数组遍历' },
        { knowledgePointId: 'kp_boundary', knowledgePointName: '边界条件处理' },
        { knowledgePointId: 'kp_complexity', knowledgePointName: '时间复杂度优化' },
      ],
      hintLevel: 1,
      hint: '试试看，如果数组中是 [2, 7, 11, 15]，目标是 9，第一次循环 i=0 时 nums[i]=2，那么你需要找的数字是 7。如何快速判断 7 是否在数组中呢？',
      question: '除了使用两层 for 循环，你能想到更快的方法吗？',
      shouldShowCode: false,
      learningSuggestion: '建议你学习哈希表（Python 中的 dict）的使用方法。哈希表可以在 O(1) 时间内完成查找。',
      createdAt: new Date().toISOString(),
    },
  };
};
