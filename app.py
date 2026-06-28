from flask import Flask, request, jsonify, render_template_string
import sqlite3, os

app = Flask(__name__)
DB = "/app/data/contacts.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

init_db()

HTML = """
<!DOCTYPE html>
<html>
<head>
  <title>Contacts</title>
  <style>
    body { font-family: sans-serif; max-width: 700px; margin: 40px auto; padding: 0 20px; }
    input { padding: 8px; margin: 4px; border: 1px solid #ccc; border-radius: 4px; }
    button { padding: 8px 16px; background: #4A90E2; color: white; border: none; border-radius: 4px; cursor: pointer; }
    table { width: 100%; border-collapse: collapse; margin-top: 24px; }
    th, td { text-align: left; padding: 10px; border-bottom: 1px solid #eee; }
    th { background: #f5f5f5; }
  </style>
</head>
<body>
  <h1>Contact Database</h1>
  <div>
    <input id="name" placeholder="Name" />
    <input id="email" placeholder="Email" />
    <input id="phone" placeholder="Phone" />
    <button onclick="addContact()">Add Contact</button>
  </div>
  <table>
    <thead><tr><th>Name</th><th>Email</th><th>Phone</th><th>Added</th></tr></thead>
    <tbody id="contacts"></tbody>
  </table>
  <script>
    async function load() {
      const res = await fetch('/api/contacts');
      const data = await res.json();
      document.getElementById('contacts').innerHTML = data.map(c => `
        <tr>
          <td>${c.name}</td>
          <td>${c.email || '-'}</td>
          <td>${c.phone || '-'}</td>
          <td>${c.created_at}</td>
        </tr>`).join('');
    }
    async function addContact() {
      const name = document.getElementById('name').value;
      const email = document.getElementById('email').value;
      const phone = document.getElementById('phone').value;
      if (!name) return alert('Name is required');
      await fetch('/api/contacts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, email, phone })
      });
      document.getElementById('name').value = '';
      document.getElementById('email').value = '';
      document.getElementById('phone').value = '';
      load();
    }
    load();
  </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/contacts', methods=['GET'])
def get_contacts():
    with get_db() as conn:
        contacts = conn.execute("SELECT * FROM contacts ORDER BY created_at DESC").fetchall()
    return jsonify([dict(c) for c in contacts])

@app.route('/api/contacts', methods=['POST'])
def add_contact():
    data = request.json
    with get_db() as conn:
        conn.execute("INSERT INTO contacts (name, email, phone) VALUES (?, ?, ?)",
                     (data['name'], data.get('email'), data.get('phone')))
    return jsonify({'status': 'ok'}), 201

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))