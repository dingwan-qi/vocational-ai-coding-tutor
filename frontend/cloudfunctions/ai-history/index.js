// 模拟：AI 对话历史（成员五字段标准对齐）
exports.main = async () => {
  return {
    code: 200, message: 'success', timestamp: new Date().toISOString(),
    data: [
      { id: 'msg_001', role: 'assistant', content: '你好！我是 AI 编程助教。我可以帮你分析代码错误、提供分层提示和知识点讲解。有什么问题随时问我！', timestamp: '2026-07-25T10:00:00' },
      { id: 'msg_002', role: 'student', content: '我这道题的嵌套循环有什么问题吗？', timestamp: '2026-07-25T10:01:00' },
      { id: 'msg_003', role: 'assistant', content: '让我看看...你的嵌套循环逻辑基本正确，但有一个效率问题。考虑使用哈希表来优化——对于每个元素，检查目标值减去当前元素的结果是否已经在哈希表中。', hintLevel: 1, knowledgePoints: [{ knowledgePointId: 'kp_hash', knowledgePointName: '哈希表' }, { knowledgePointId: 'kp_complexity', knowledgePointName: '时间复杂度' }], timestamp: '2026-07-25T10:02:00' },
    ],
  };
};
