// 模拟：资源列表
exports.main = async () => {
  const resources = [
    { id: 'res_001', courseId: 'course_001', courseName: 'Python 编程基础', title: 'Python 基础语法速查表', description: '包含 Python 常用语法、数据类型和内置函数的速查表', fileType: 'pdf', fileSize: 2.5 * 1024 * 1024, downloadUrl: '#', createdAt: '2026-07-02T09:00:00' },
    { id: 'res_002', courseId: 'course_001', courseName: 'Python 编程基础', title: 'Python 练习题集', description: '100道 Python 编程练习，从易到难，适合课后巩固', fileType: 'pdf', fileSize: 3.8 * 1024 * 1024, downloadUrl: '#', createdAt: '2026-07-03T09:00:00' },
    { id: 'res_003', courseId: 'course_002', courseName: 'Java 程序设计', title: 'Java 面向对象编程课件', description: '详细介绍 Java OOP 四大特性的教学课件', fileType: 'pptx', fileSize: 5.2 * 1024 * 1024, downloadUrl: '#', createdAt: '2026-07-06T09:00:00' },
    { id: 'res_004', courseId: 'course_003', courseName: 'SQL 数据库实战', title: 'SQL 示例数据库脚本', description: '包含学生、成绩、商品和订单表的建库脚本和示例数据', fileType: 'sql', fileSize: 15.6 * 1024, downloadUrl: '#', createdAt: '2026-07-09T09:00:00' },
    { id: 'res_005', courseId: 'course_004', courseName: '前端开发入门', title: 'HTML+CSS 参考手册', description: '前端开发常用标签和 CSS 属性参考', fileType: 'zip', fileSize: 8.1 * 1024 * 1024, downloadUrl: '#', createdAt: '2026-07-11T09:00:00' },
    { id: 'res_006', courseId: 'course_005', courseName: '后端接口开发', title: 'RESTful API 设计规范', description: 'RESTful API 设计最佳实践文档', fileType: 'docx', fileSize: 1.2 * 1024 * 1024, downloadUrl: '#', createdAt: '2026-07-16T09:00:00' },
  ];
  return {
    code: 200, message: 'success', timestamp: new Date().toISOString(),
    data: { items: resources, total: resources.length, page: 1, pageSize: 10 },
  };
};
