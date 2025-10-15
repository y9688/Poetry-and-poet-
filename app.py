
import sqlite3
from flask import Flask, render_template, request, url_for, flash, redirect

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    conn = get_db_connection()
    poets = conn.execute('SELECT * FROM poets').fetchall()
    eras = conn.execute('SELECT * FROM eras').fetchall()
    poems = conn.execute('SELECT p.id, p.title, poets.name as poet_name FROM poems p JOIN poets ON p.poet_id = poets.id').fetchall()
    conn.close()
    return render_template('index.html', poets=poets, eras=eras, poems=poems)

@app.route('/poet/<int:poet_id>')
def poet_detail(poet_id):
    conn = get_db_connection()
    poet = conn.execute("SELECT p.*, e.name as era_name FROM poets p LEFT JOIN eras e ON p.era_id = e.id WHERE p.id = ?", (poet_id,)).fetchone()
    poems = conn.execute('SELECT * FROM poems WHERE poet_id = ?', (poet_id,)).fetchall()
    conn.close()
    if poet is None:
        flash('الشاعر غير موجود.')
        return redirect(url_for('index'))
    return render_template('poet_detail.html', poet=poet, poems=poems)

@app.route('/poem/<int:poem_id>')
def poem_detail(poem_id):
    conn = get_db_connection()
    poem = conn.execute("SELECT p.*, poets.name as poet_name, e.name as era_name FROM poems p JOIN poets ON p.poet_id = poets.id LEFT JOIN eras e ON p.era_id = e.id WHERE p.id = ?", (poem_id,)).fetchone()
    conn.close()
    if poem is None:
        flash('القصيدة غير موجودة.')
        return redirect(url_for('index'))
    return render_template('poem_detail.html', poem=poem)

@app.route('/era/<int:era_id>')
def era_detail(era_id):
    conn = get_db_connection()
    era = conn.execute('SELECT * FROM eras WHERE id = ?', (era_id,)).fetchone()
    poets = conn.execute('SELECT * FROM poets WHERE era_id = ?', (era_id,)).fetchall()
    poems = conn.execute('SELECT p.id, p.title, poets.name as poet_name FROM poems p JOIN poets ON p.poet_id = poets.id WHERE p.era_id = ?', (era_id,)).fetchall()
    conn.close()
    if era is None:
        flash('العصر غير موجود.')
        return redirect(url_for('index'))
    return render_template('era_detail.html', era=era, poets=poets, poems=poems)

@app.route('/search', methods=['GET'])
def search():
    query = request.args.get('query', '')
    conn = get_db_connection()
    search_results = []
    if query:
        # Search poets
        poets_results = conn.execute(
            "SELECT id, name, 'poet' as type FROM poets WHERE name LIKE ?",
            ('%' + query + '%',) ).fetchall()
        search_results.extend(poets_results)

        # Search poems by title or text
        poems_results = conn.execute(
            "SELECT id, title, 'poem' as type FROM poems WHERE title LIKE ? OR text LIKE ?",
            ('%' + query + '%', '%' + query + '%') ).fetchall()
        search_results.extend(poems_results)

    conn.close()
    return render_template('search_results.html', query=query, results=search_results)

if __name__ == '__main__':
    app.run(debug=True)

