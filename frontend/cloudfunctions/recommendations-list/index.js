// 模拟：推荐练习（成员五字段标准对齐）
exports.main = async () => {
  return {
    code: 200, message: 'success', timestamp: new Date().toISOString(),
    data: [
      { taskId: 'task_006', title: '斐波那契数列', taskType: 'algorithm', difficulty: 'practice', knowledgePoints: [{ knowledgePointId: 'kp_recursion', knowledgePointName: '递归' }, { knowledgePointId: 'kp_dp', knowledgePointName: '动态规划' }], reason: '你的递归和动态规划掌握度较低，建议通过此题巩固', priority: 1 },
      { taskId: 'task_005', title: '个人主页设计', taskType: 'frontend', difficulty: 'basic', knowledgePoints: [{ knowledgePointId: 'fe_html', knowledgePointName: 'HTML结构' }, { knowledgePointId: 'fe_css', knowledgePointName: 'CSS布局' }], reason: '前端开发能力较弱，从基础题开始提升', priority: 2 },
      { taskId: 'task_004', title: '学生成绩查询', taskType: 'database', difficulty: 'practice', knowledgePoints: [{ knowledgePointId: 'sql_join', knowledgePointName: '多表查询' }, { knowledgePointId: 'sql_groupby', knowledgePointName: 'GROUP BY' }], reason: 'SQL 多表查询还需加强练习', priority: 3 },
      { taskId: 'task_007', title: '用户注册接口', taskType: 'backend', difficulty: 'practice', knowledgePoints: [{ knowledgePointId: 'be_restful', knowledgePointName: 'RESTful' }, { knowledgePointId: 'be_status', knowledgePointName: '状态码' }], reason: '后端开发是新的学习方向，建议开始接触', priority: 4 },
    ],
  };
};
