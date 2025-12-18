# test/test_boundary.py
import requests
import unittest

class BoundaryTests(unittest.TestCase):
    BASE_URL = "http://localhost:5000"
    
    def setUp(self):
        # 每次测试前，你需要手动重置数据库，或者保证用户'student'没有借书
        self.session = requests.Session()
        # 先登录
        self.session.post(f"{self.BASE_URL}/login", data={'username': 'student', 'password': '123456'})

    def test_max_book_limit(self):
        """测试用户最多只能借阅 3 本书"""
        print("\n=== 开始执行边界测试: 最大借阅限制 (Max 3) ===")
        
        # 尝试借阅前3本 (应该成功)
        # 假设书籍ID 1, 2, 3 存在
        for i in range(1, 4):
            response = self.session.get(f"{self.BASE_URL}/borrow/{i}")
            print(f"尝试借阅第 {i} 本书: 状态码 {response.status_code}")
        
        # 尝试借阅第4本 (应该触发边界限制)
        print("尝试借阅第 4 本书 (边界值)...")
        response = self.session.get(f"{self.BASE_URL}/borrow/4")
        
        # 检查页面内容是否包含错误提示
        if "最多同时借阅 3 本" in response.text or "Limit" in response.text:
            print("✅ 通过: 系统成功拦截了第 4 本书的借阅请求。")
        else:
            print("❌ 失败: 系统允许了第 4 本书借阅 (或者书籍已借完)。")

if __name__ == "__main__":
    unittest.main()