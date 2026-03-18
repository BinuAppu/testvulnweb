from flask import Flask, request, render_template_string
import sqlite3
import os

app = Flask(__name__)

# Initialize Database
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    # Clear existing data to avoid duplicates over multiple runs
    cursor.execute("DELETE FROM users")
    cursor.execute("INSERT INTO users (username, password) VALUES ('admin', 'supersecretpassword123')")
    cursor.execute("INSERT INTO users (username, password) VALUES ('guest', 'guest')")
    conn.commit()
    conn.close()

# Initialize DB on startup
init_db()

# HTML Template for the application
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Corporate Login Portal</title>
    <style>
        body { 
            font-family: 'Inter', Arial, sans-serif; 
            display: flex; 
            justify-content: center; 
            align-items: center; 
            height: 100vh; 
            background-color: #1a1a2e; 
            color: #fff;
            margin: 0;
        }
        .login-box { 
            background: rgba(255, 255, 255, 0.05); 
            padding: 40px; 
            border-radius: 12px; 
            box-shadow: 0 8px 32px rgba(0,0,0,0.3); 
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            width: 350px; 
        }
        h2 { margin-top: 0; text-align: center; color: #e94560; }
        input { 
            width: 100%; 
            padding: 12px; 
            margin: 10px 0; 
            background: rgba(0,0,0,0.2); 
            border: 1px solid rgba(255,255,255,0.2); 
            border-radius: 6px; 
            box-sizing: border-box; 
            color: #fff; 
        }
        input:focus { outline: none; border-color: #e94560; }
        button { 
            width: 100%; 
            padding: 12px; 
            background-color: #e94560; 
            color: white; 
            border: none; 
            border-radius: 6px; 
            cursor: pointer; 
            font-weight: bold;
            transition: background 0.3s ease;
            margin-top: 10px;
        }
        button:hover { background-color: #d1304b; }
        .message { margin-top: 15px; font-size: 14px; text-align: center; }
        .error { color: #ff6b6b; }
        .success { color: #51cf66; }
    </style>
</head>
<body>
    <div class="login-box">
        <h2>Corporate Portal</h2>
        <form method="POST" action="/login">
            <input type="text" name="username" placeholder="Username" required>
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit">Login</button>
        </form>
        {% if error %}
            <div class="message error">{{ error }}</div>
        {% endif %}
        {% if success %}
            <div class="message success">{{ success }}</div>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # VULNERABLE SQL QUERY (SQL Injection vulnerability here!)
    # Intentionally concatenating user input directly into the SQL query without parameterization
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    
    try:
        # Executes the vulnerable query
        cursor.execute(query)
        user = cursor.fetchone()
        
        if user:
            return render_template_string(HTML_TEMPLATE, success=f"Welcome back, {user[1]}! Authentication successful.")
        else:
            return render_template_string(HTML_TEMPLATE, error="Invalid username or password.")
    except Exception as e:
        # Error-based SQL injection leakage
        return render_template_string(HTML_TEMPLATE, error=f"Database error: {str(e)}")
    finally:
        conn.close()

if __name__ == '__main__':
    # Add hidden directory creation if it doesn't exist
    if not os.path.exists('corp'):
        os.makedirs('corp')
    
    app.run(debug=True, host='0.0.0.0', port=5000)
