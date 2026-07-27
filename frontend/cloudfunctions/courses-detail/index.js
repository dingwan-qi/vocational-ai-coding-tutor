// 模拟：课程详情
exports.main = async (event) => {
  const id = event.path?.split('/').pop() || 'course_001';
  const courseMap = {
    course_001: { id: 'course_001', name: 'Python 编程基础', description: '从零开始学习 Python 编程语言，掌握变量、循环、函数和面向对象编程等核心概念。本课程包含基础语法、数据类型、流程控制、函数定义、类和对象等内容。', taskTypes: ['algorithm'], taskCount: 12, completedCount: 5, progress: 42, createdAt: '2026-07-01T09:00:00' },
    course_002: { id: 'course_002', name: 'Java 程序设计', description: '学习 Java 语法、面向对象编程、集合框架和异常处理。', taskTypes: ['algorithm', 'backend'], taskCount: 15, completedCount: 8, progress: 53, createdAt: '2026-07-05T09:00:00' },
    course_003: { id: 'course_003', name: 'SQL 数据库实战', description: '掌握 SQL 查询、表设计、连接查询等数据库核心技能。', taskTypes: ['database'], taskCount: 10, completedCount: 3, progress: 30, createdAt: '2026-07-08T09:00:00' },
    course_004: { id: 'course_004', name: '前端开发入门', description: '学习 HTML、CSS 和 JavaScript，构建完整用户界面。', taskTypes: ['frontend'], taskCount: 10, completedCount: 1, progress: 10, createdAt: '2026-07-10T09:00:00' },
    course_005: { id: 'course_005', name: '后端接口开发', description: '学习 RESTful API 设计和后端开发。', taskTypes: ['backend'], taskCount: 8, completedCount: 0, progress: 0, createdAt: '2026-07-15T09:00:00' },
  };
  return {
    code: 200, message: 'success', timestamp: new Date().toISOString(),
    data: courseMap[id] || null,
  };
};
