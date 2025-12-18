# test/test_database.py
import sqlite3
import unittest

class DatabaseTests(unittest.TestCase):
    def test_inventory_update(self):
        """测试借书后，数据库中的库存是否正确减少"""
        print("\n=== 开始执行数据库一致性测试 ===")
        
        conn = sqlite3.connect('../library.db') # 注意路径，可能需要调整
        cursor = conn.cursor()
        
        # 1. 获取借书前的库存 (以 ID=1 的书为例)
        cursor.execute("SELECT available_stock FROM books WHERE id=1")
        initial_stock = cursor.fetchone()[0]
        print(f"初始库存: {initial_stock}")
        
        # 注意：这里需要你手动在网页上点一下借阅，或者运行其他脚本借阅
        # 为了演示，我们假设已经借了一本，这里我们手动检查逻辑
        # 真正的测试应该配合 Selenium 运行
        
        print("请确保已执行一次借阅操作...")
        
        # 2. 检查 Loans 表是否有记录
        cursor.execute("SELECT COUNT(*) FROM loans WHERE book_id=1")
        loan_count = cursor.fetchone()[0]
        
        # 3. 验证逻辑：当前库存 + 借出数量 应该等于 总库存
        cursor.execute("SELECT total_stock, available_stock FROM books WHERE id=1")
        row = cursor.fetchone()
        total = row[0]
        current = row[1]
        
        print(f"数据库校验: 总库存({total}) = 当前库存({current}) + 借出记录({loan_count})")
        
        self.assertEqual(total, current + loan_count, "数据库数据不一致！库存未能正确扣减。")
        print("✅ 数据库测试通过：库存数据准确。")
        
        conn.close()

if __name__ == "__main__":
    unittest.main()