
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_here_change_in_production'

# Database
DATABASE = 'students.db'

def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with required tables"""
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_number TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            course TEXT NOT NULL,
            year INTEGER NOT NULL,
            address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    """Home page - Display all students"""
    conn = get_db_connection()
    students = conn.execute('SELECT * FROM students ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('index.html', students=students)

@app.route('/add', methods=['GET', 'POST'])
def add_student():
    """Add a new student"""
    if request.method == 'POST':
        roll_number = request.form['roll_number']
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        course = request.form['course']
        year = request.form['year']
        address = request.form['address']
        
        try:
            conn = get_db_connection()
            conn.execute(
                'INSERT INTO students (roll_number, name, email, phone, course, year, address) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (roll_number, name, email, phone, course, year, address)
            )
            conn.commit()
            conn.close()
            flash('Student added successfully!', 'success')
            return redirect(url_for('index'))
        except sqlite3.IntegrityError:
            flash('Roll number already exists!', 'error')
            return redirect(url_for('add_student'))
    
    return render_template('add_student.html')

@app.route('/view/<int:id>')
def view_student(id):
    """View student details"""
    conn = get_db_connection()
    student = conn.execute('SELECT * FROM students WHERE id = ?', (id,)).fetchone()
    conn.close()
    
    if student is None:
        flash('Student not found!', 'error')
        return redirect(url_for('index'))
    
    return render_template('view_student.html', student=student)

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    """Edit student information"""
    conn = get_db_connection()
    student = conn.execute('SELECT * FROM students WHERE id = ?', (id,)).fetchone()
    
    if student is None:
        flash('Student not found!', 'error')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        course = request.form['course']
        year = request.form['year']
        address = request.form['address']
        
        conn.execute(
            'UPDATE students SET name = ?, email = ?, phone = ?, course = ?, year = ?, address = ? WHERE id = ?',
            (name, email, phone, course, year, address, id)
        )
        conn.commit()
        conn.close()
        flash('Student updated successfully!', 'success')
        return redirect(url_for('view_student', id=id))
    
    conn.close()
    return render_template('edit_student.html', student=student)

@app.route('/delete/<int:id>')
def delete_student(id):
    """Delete a student record"""
    conn = get_db_connection()
    conn.execute('DELETE FROM students WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Student deleted successfully!', 'success')
    return redirect(url_for('index'))

@app.route('/search', methods=['GET', 'POST'])
def search_student():
    """Search for students"""
    if request.method == 'POST':
        search_term = request.form['search_term']
        conn = get_db_connection()
        students = conn.execute(
            'SELECT * FROM students WHERE name LIKE ? OR roll_number LIKE ? OR email LIKE ?',
            ('%' + search_term + '%', '%' + search_term + '%', '%' + search_term + '%')
        ).fetchall()
        conn.close()
        return render_template('search_results.html', students=students, search_term=search_term)
    
    return render_template('search.html')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
