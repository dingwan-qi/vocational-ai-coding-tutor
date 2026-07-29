// 模拟：能力画像
exports.main = async () => {
  return {
    code: 200, message: 'success', timestamp: new Date().toISOString(),
    data: {
      studentId: 'stu_001',
      overallLevel: 'beginner',
      overallScore: 62,
      knowledgeMastery: [
        { knowledgePoint: '数组', mastery: 85, correctRate: 90, hintCount: 2, errorCount: 1, lastPracticed: '2026-07-20T14:30:00' },
        { knowledgePoint: '哈希表', mastery: 60, correctRate: 67, hintCount: 5, errorCount: 3, lastPracticed: '2026-07-22T16:00:00' },
        { knowledgePoint: '字符串', mastery: 72, correctRate: 75, hintCount: 3, errorCount: 2, lastPracticed: '2026-07-21T10:15:00' },
        { knowledgePoint: '循环', mastery: 90, correctRate: 95, hintCount: 1, errorCount: 1, lastPracticed: '2026-07-20T14:30:00' },
        { knowledgePoint: '递归', mastery: 30, correctRate: 40, hintCount: 8, errorCount: 5, lastPracticed: '2026-07-23T09:30:00' },
        { knowledgePoint: '动态规划', mastery: 25, correctRate: 33, hintCount: 10, errorCount: 6, lastPracticed: '2026-07-23T09:30:00' },
        { knowledgePoint: 'SQL查询', mastery: 50, correctRate: 60, hintCount: 4, errorCount: 3, lastPracticed: '2026-07-19T11:00:00' },
        { knowledgePoint: 'HTML结构', mastery: 40, correctRate: 50, hintCount: 2, errorCount: 1, lastPracticed: '2026-07-18T15:00:00' },
      ],
      abilityDimensions: [
        { dimension: 'programming', score: 70, label: '编程能力' },
        { dimension: 'database', score: 50, label: '数据库' },
        { dimension: 'frontend', score: 40, label: '前端开发' },
        { dimension: 'backend', score: 35, label: '后端开发' },
        { dimension: 'debugging', score: 55, label: '调试能力' },
        { dimension: 'independentProblemSolving', score: 60, label: '独立解题' },
      ],
      totalSubmissions: 24,
      acceptedRate: 58,
      avgAttempts: 2.3,
      learningHours: 18,
      updatedAt: '2026-07-25T12:00:00',
    },
  };
};
