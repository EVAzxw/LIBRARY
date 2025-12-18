import sqlite3
import os
from datetime import datetime

# 数据库连接函数 (保持不变)
def get_db_connection():
    conn = sqlite3.connect('library.db') # 注意：数据库名改为 library.db
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    
    # 1. 清理旧表
    conn.execute('DROP TABLE IF EXISTS loans')
    conn.execute('DROP TABLE IF EXISTS books')
    conn.execute('DROP TABLE IF EXISTS users')
    
    # 2. 创建用户表 (保持不变)
    conn.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT NOT NULL,
            full_name TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 3. 创建书籍表 (替代 Accounts 表)
    conn.execute('''
        CREATE TABLE books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            total_stock INTEGER NOT NULL, -- 总库存
            available_stock INTEGER NOT NULL, -- 当前可用库存
            isbn TEXT UNIQUE
        )
    ''')
    
    # 4. 创建借阅记录表 (替代 Transactions 表)
    conn.execute('''
        CREATE TABLE loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            book_id INTEGER NOT NULL,
            loan_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            return_date DATETIME,
            status TEXT DEFAULT 'Borrowed', -- Borrowed 或 Returned
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (book_id) REFERENCES books (id)
        )
    ''')
    
    # 5. 插入测试数据
    print("正在初始化图书馆数据...")
    
    # 插入默认用户 (admin/admin123)
    conn.execute("INSERT INTO users (username, password, email, full_name) VALUES (?, ?, ?, ?)",
                 ('admin', 'admin123', 'admin@library.com', 'Admin User'))
    conn.execute("INSERT INTO users (username, password, email, full_name) VALUES (?, ?, ?, ?)",
                 ('student', '123456', 'student@school.com', 'Test Student'))

    # 插入书籍数据
    books = [
        ('Python编程：从入门到实践', 'Eric Matthes', 5, 5, '978-7115428028'),
        ('三体全集', '刘慈欣', 3, 3, '978-7536692930'),
        ('软件测试的艺术', 'Glenford J. Myers', 2, 2, '978-7111376835'),
        ('深入理解计算机系统', 'Randal E. Bryant', 10, 10, '978-7111544979'),
        ('算法导论', 'Thomas H. Cormen', 4, 4, '978-7111407010')
    ]
    
    for book in books:
        conn.execute('INSERT INTO books (title, author, total_stock, available_stock, isbn) VALUES (?, ?, ?, ?, ?)', book)
    
    conn.commit()
    conn.close()
    print("图书馆数据库 (library.db) 初始化完成！")

if __name__ == '__main__':
    init_db()