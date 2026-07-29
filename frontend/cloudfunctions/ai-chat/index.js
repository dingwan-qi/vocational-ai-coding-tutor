// 模拟：AI 对话（成员五字段标准对齐）
exports.main = async (event) => {
  const { message } = JSON.parse(event.body || '{}');
  const reply = {
    id: 'msg_' + Date.now().toString(36),
    role: 'assistant',
    content: message?.includes('哈希表')
      ? '很好的思路！哈希表确实是最优解法。遍历数组时，计算 target-nums[i]，检查差值是否在哈希表中。如果在就找到了答案，否则存入当前元素。只需一次遍历！'
      : '好的，让我帮你分析一下。你可以逐行检查代码逻辑，特别注意循环条件和返回值的处理。要我逐步帮你排查吗？',
    hintLevel: 2,
    knowledgePoints: [
      { knowledgePointId: 'kp_hash', knowledgePointName: '哈希表' },
      { knowledgePointId: 'kp_complexity', knowledgePointName: '算法优化' },
    ],
    timestamp: new Date().toISOString(),
  };
  return { code: 200, message: 'success', timestamp: new Date().toISOString(), data: reply };
};
