// 模拟：课程列表
exports.main = async () => {
  const courses = [
    { id: 'course_001', name: 'Python 编程基础', description: '从零开始学习 Python 编程语言，掌握变量、循环、函数和面向对象编程等核心概念。', coverImage: '', taskTypes: ['algorithm'], taskCount: 12, completedCount: 5, progress: 42, createdAt: '2026-07-01T09:00:00' },
    { id: 'course_002', name: 'Java 程序设计', description: '学习 Java 语法、面向对象编程、集合框架和异常处理，为后端开发打下坚实基础。', coverImage: '', taskTypes: ['algorithm', 'backend'], taskCount: 15, completedCount: 8, progress: 53, createdAt: '2026-07-05T09:00:00' },
    { id: 'course_003', name: 'SQL 数据库实战', description: '掌握 SQL 查询、表设计、连接查询、分组查询和子查询等数据库核心技能。', coverImage: '', taskTypes: ['database'], taskCount: 10, completedCount: 3, progress: 30, createdAt: '2026-07-08T09:00:00' },
    { id: 'course_004', name: '前端开发入门', description: '学习 HTML 页面结构、CSS 样式设计和 JavaScript 交互逻辑，构建完整的用户界面。', coverImage: '', taskTypes: ['frontend'], taskCount: 10, completedCount: 1, progress: 10, createdAt: '2026-07-10T09:00:00' },
    { id: 'course_005', name: '后端接口开发', description: '学习 RESTful API 设计、请求参数处理、状态码规范和数据库操作。', coverImage: '', taskTypes: ['backend'], taskCount: 8, completedCount: 0, progress: 0, createdAt: '2026-07-15T09:00:00' },
  ];
  return {
    code: 200, message: 'success', timestamp: new Date().toISOString(),
    data: { items: courses, total: courses.length, page: 1, pageSize: 10 },
  };
};
