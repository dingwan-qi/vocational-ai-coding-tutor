// 模拟：个人信息
exports.main = async () => {
  return {
    code: 200, message: 'success', timestamp: new Date().toISOString(),
    data: { id: 'stu_001', name: '张同学', email: 'student@example.com', role: 'student', avatar: '', createdAt: '2026-07-01T09:00:00' },
  };
};
