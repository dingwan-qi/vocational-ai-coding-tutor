// 模拟：任务详情（成员五字段标准对齐）
exports.main = async (event) => {
  const id = event.path?.split('/').pop() || 'task_001';
  const task = {
    id,
    courseId: 'course_001', courseName: 'Python 编程基础',
    title: '两数之和',
    description: '给定一个整数数组 nums 和一个整数目标值 target，请你找出和为目标值 target 的两个整数，并返回它们的数组下标。\n\n**示例：**\n- 输入：nums=[2,7,11,15], target=9 → 输出：[0,1]',
    taskType: 'algorithm', language: 'python', difficulty: 'basic',
    knowledgePoints: [
      { knowledgePointId: 'kp_array', knowledgePointName: '数组' },
      { knowledgePointId: 'kp_hash', knowledgePointName: '哈希表' },
      { knowledgePointId: 'kp_pointer', knowledgePointName: '双指针' },
    ],
    timeLimit: 2000, memoryLimit: 128, testCaseCount: 3,
    template: '# 请在此编写 Python 代码\n\ndef twoSum(nums, target):\n    # TODO: 实现你的解决方案\n    pass\n\nif __name__ == "__main__":\n    result = twoSum([2, 7, 11, 15], 9)\n    print(result)',
    testCases: [
      { caseId: 'tc_1', id: 'tc_1', input: '[2,7,11,15], 9', expectedOutput: '[0, 1]', score: 35, isHidden: false },
      { caseId: 'tc_2', id: 'tc_2', input: '[3,2,4], 6', expectedOutput: '[1, 2]', score: 35, isHidden: false },
      { caseId: 'tc_3', id: 'tc_3', input: '[3,3], 6', expectedOutput: '[0, 1]', score: 30, isHidden: true },
    ],
    createdAt: '2026-07-02T09:00:00',
  };
  return { code: 200, message: 'success', timestamp: new Date().toISOString(), data: task };
};
