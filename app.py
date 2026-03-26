from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# DB connection
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn


# HOME
@app.route('/')
def home():
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM expenses').fetchall()
    conn.close()

    total = sum(row['amount'] for row in rows)

    category_total = {}
    for row in rows:
        cat = row['category']
        category_total[cat] = category_total.get(cat, 0) + row['amount']

    return render_template(
        'index.html',
        expenses=rows,
        total=total if rows else None,
        category_total=category_total if rows else None,
        risk=None,
        color=None
    )


# ADD
@app.route('/expense', methods=['POST'])
def expense():
    amount = float(request.form['amount'])
    category = request.form['category']

    conn = get_db_connection()
    conn.execute(
        'INSERT INTO expenses (amount, category) VALUES (?, ?)',
        (amount, category)
    )
    conn.commit()
    conn.close()

    return redirect(url_for('home'))


# DELETE
@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM expenses WHERE id = ?', (id,))
    conn.commit()
    conn.close()

    return redirect(url_for('home'))


# EDIT
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    conn = get_db_connection()

    expense = conn.execute(
        'SELECT * FROM expenses WHERE id = ?',
        (id,)
    ).fetchone()

    if request.method == 'POST':
        amount = float(request.form['amount'])
        category = request.form['category']

        conn.execute(
            'UPDATE expenses SET amount = ?, category = ? WHERE id = ?',
            (amount, category, id)
        )
        conn.commit()
        conn.close()

        return redirect(url_for('home'))

    conn.close()
    return render_template('edit.html', expense=expense)


# INIT DB
@app.route('/init')
def init_db():
    conn = get_db_connection()

    conn.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL,
            category TEXT
        )
    ''')

    conn.commit()
    conn.close()

    return "Database created successfully!"


if __name__ == '__main__':
    app.run(debug=True, port=8000)