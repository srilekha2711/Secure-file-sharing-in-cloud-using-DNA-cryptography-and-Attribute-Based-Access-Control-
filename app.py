import os
import time
import tempfile
from flask import Flask, render_template, request, redirect, url_for, session, send_file
from werkzeug.security import generate_password_hash, check_password_hash
import dna_crypto
import abac
from main import authenticate, upload_file, download_file, list_files

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Change this in production!

USERS = {
    'user1': generate_password_hash('password123'),
    'user2': generate_password_hash('password456')
}

@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        department = request.form.get('department')
        role = request.form.get('role')
        if username in USERS:
            error = 'Username already exists'
        elif not username or not password:
            error = 'Both username and password are required'
        elif not department or not role:
            error = 'Department and role are required'
        else:
            USERS[username] = generate_password_hash(password)
            abac.users[username] = {
                'role': role,
                'department': department,
                'clearance_level': 1,
                'projects': [],
                'location': 'office'
            }
            return redirect(url_for('login'))
    return render_template('register.html', error=error)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in USERS and check_password_hash(USERS[username], password):
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            error = 'Invalid username or password'
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    user = session['username']

    service = authenticate()
    all_files = list_files(service) or []
    authorized_files = [f for f in all_files if abac.check_access(user, f)]

    return render_template('dashboard.html', user=user, files=authorized_files)

@app.route('/upload', methods=['POST'])
def upload():
    if 'username' not in session:
        return redirect(url_for('login'))
    user = session['username']

    uploaded_file = request.files.get('file')
    if not uploaded_file:
        return "No file uploaded", 400

    department = request.form.get('department', 'IT')
    access_level = request.form.get('access_level', 'public')

    temp_plain_path = 'temp_upload.txt'
    uploaded_file.save(temp_plain_path)

    unique_filename = f'encrypted_upload_{int(time.time())}.txt'
    dna_crypto.encrypt_file(temp_plain_path, unique_filename)

    service = authenticate()

    file_properties = {
        'department': department,
        'access_level': access_level,
        'uploaded_by': user,
        'upload_time': str(int(time.time()))
    }

    uploaded_file_meta = upload_file(service, user, unique_filename, unique_filename, file_properties)

    os.remove(temp_plain_path)
    os.remove(unique_filename)

    if uploaded_file_meta:
        return redirect(url_for('dashboard'))
    else:
        return "File upload failed", 500

@app.route('/download/<file_id>')
def download(file_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    user = session['username']

    service = authenticate()

    all_files = list_files(service) or []
    target_file = next((f for f in all_files if f.get('id') == file_id), None)

    if not target_file or not abac.check_access(user, target_file):
        return "Access denied", 403

    encrypted_temp = tempfile.NamedTemporaryFile(delete=False)
    decrypted_temp = tempfile.NamedTemporaryFile(delete=False)

    download_file(service, user, file_id, encrypted_temp.name)
    encrypted_temp.close()

    dna_crypto.decrypt_file(encrypted_temp.name, decrypted_temp.name)

    decrypted_temp.close()
    os.remove(encrypted_temp.name)

    return send_file(decrypted_temp.name, as_attachment=True, download_name='decrypted_file.txt')

@app.route('/view/<file_id>')
def view(file_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    user = session['username']

    service = authenticate()

    all_files = list_files(service) or []
    target_file = next((f for f in all_files if f.get('id') == file_id), None)

    if not target_file or not abac.check_access(user, target_file):
        return "Access denied", 403

    encrypted_temp = tempfile.NamedTemporaryFile(delete=False)
    download_file(service, user, file_id, encrypted_temp.name)
    encrypted_temp.close()

    decrypted_temp = tempfile.NamedTemporaryFile(delete=False)
    dna_crypto.decrypt_file(encrypted_temp.name, decrypted_temp.name)

    try:
        with open(decrypted_temp.name, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
    except:
        content = "Cannot display content (may be binary)."

    os.remove(encrypted_temp.name)
    os.remove(decrypted_temp.name)

    return render_template('view_file.html', file_content=content, file_name=target_file.get('name'))

@app.route('/')
def root():
    return redirect(url_for('login'))

if __name__ == '__main__':
    #print(USERS)
    app.run(debug=True)
