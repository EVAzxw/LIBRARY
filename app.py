from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os
from database import init_db, get_db_connection

app = Flask(__name__)
app.secret_key = 'library-secret-key-2025'
app.config['DATABASE'] = 'library.db'

# 首次运行时初始化数据库
if __name__ == '__main__':
    if not os.path.exists('library.db'):
        init_db()

@app.route('/')
def index():
    # 首页显示所有书籍
    conn = get_db_connection()
    books = conn.execute('SELECT * FROM books').fetchall()
    conn.close()
    return render_template('index.html', books=books)

@app.route('/register', methods=['GET', 'POST'])
def register():
    # (逻辑保持不变，直接复用原代码，只修改重定向)
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO users (username, password, email) VALUES (?, ?, ?)',
                         (username, password, email))
            conn.commit()
            flash('注册成功！请登录。', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('用户名已存在！', 'error')
        finally:
            conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        # 使用安全的参数化查询
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', 
                          (username, password)).fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('登录成功！', 'success')
            return redirect(url_for('index'))
        else:
            flash('用户名或密码错误！', 'error')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# --- 核心功能：借书 (替代 Transfer) ---
@app.route('/borrow/<int:book_id>')
def borrow(book_id):
    if 'user_id' not in session:
        flash('请先登录再借书！', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    try:
        # 1. 检查书籍是否存在且有库存
        book = conn.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
        if not book or book['available_stock'] <= 0:
            flash('借阅失败：该书库存不足！', 'error')
            return redirect(url_for('index'))

        # 2. 【易斌的任务点】边界检查：每人最多借 3 本
        current_loans = conn.execute('SELECT COUNT(*) FROM loans WHERE user_id = ? AND status = "Borrowed"', 
                                   (session['user_id'],)).fetchone()[0]
        if current_loans >= 3:
            flash('借阅限制：每人最多同时借阅 3 本书！(边界测试触发)', 'error')
            return redirect(url_for('index'))

        # 3. 执行借阅：扣减库存，添加记录
        conn.execute('UPDATE books SET available_stock = available_stock - 1 WHERE id = ?', (book_id,))
        conn.execute('INSERT INTO loans (user_id, book_id) VALUES (?, ?)', (session['user_id'], book_id))
        conn.commit()
        
        flash(f'成功借阅《{book["title"]}》！', 'success')
        
    except Exception as e:
        conn.rollback()
        flash(f'系统错误: {str(e)}', 'error')
    finally:
        conn.close()
        
    return redirect(url_for('profile'))

# --- 个人中心 (替代 Profile) ---
@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    # 查询当前用户正在借阅的书
    my_books = conn.execute('''
        SELECT books.title, books.author, loans.loan_date, loans.id as loan_id
        FROM loans 
        JOIN books ON loans.book_id = books.id 
        WHERE loans.user_id = ? AND loans.status = 'Borrowed'
    ''', (session['user_id'],)).fetchall()
    conn.close()
    
    return render_template('profile.html', loans=my_books, username=session['username'])

# --- 还书功能 ---
@app.route('/return/<int:loan_id>')
def return_book(loan_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    # 查找这条借阅记录
    loan = conn.execute('SELECT * FROM loans WHERE id = ?', (loan_id,)).fetchone()
    
    if loan and loan['status'] == 'Borrowed':
        # 1. 更新借阅状态
        conn.execute('UPDATE loans SET status = "Returned", return_date = CURRENT_TIMESTAMP WHERE id = ?', (loan_id,))
        # 2. 恢复书籍库存
        conn.execute('UPDATE books SET available_stock = available_stock + 1 WHERE id = ?', (loan['book_id'],))
        conn.commit()
        flash('还书成功！', 'success')
    
    conn.close()
    return redirect(url_for('profile'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)