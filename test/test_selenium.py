# test/test_selenium.py
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import unittest
import time

class LibraryUITests(unittest.TestCase):
    def setUp(self):
        self.driver = webdriver.Chrome() 
        self.driver.implicitly_wait(10)
        self.base_url = "http://localhost:5000"
    
    def test_borrow_flow(self):
        driver = self.driver
        print("\n=== 开始 Selenium 自动化测试: 借书流程 ===")
        
        # 1. 打开登录页
        driver.get(self.base_url + "/login")
        
        # 2. 登录
        driver.find_element(By.NAME, "username").send_keys("student")
        driver.find_element(By.NAME, "password").send_keys("123456")
        driver.find_element(By.TAG_NAME, "button").click()
        
        # 3. 验证是否跳到了首页 (检查是否有书籍列表)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "table"))
        )
        
        # 4. 点击第一本书的 "借阅" 按钮
        # 假设借阅按钮是表格里包含 "借阅"文字的链接
        borrow_btn = driver.find_element(By.XPATH, "//a[contains(text(), '借阅')]")
        book_title = driver.find_element(By.XPATH, "//tr[2]/td[1]").text # 获取第一本书名用于验证
        borrow_btn.click()
        
        # 5. 验证是否跳到了个人中心 (Profile)
        WebDriverWait(driver, 10).until(
            EC.url_contains("profile")
        )
        
        # 6. 验证已借阅列表中是否有刚才那本书
        page_source = driver.page_source
        self.assertIn(book_title, page_source)
        print(f"✅ 自动化测试通过: 成功借阅书籍《{book_title}》")

    def tearDown(self):
        self.driver.quit()

if __name__ == "__main__":
    unittest.main()