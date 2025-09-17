from flask import Flask, render_template, request, session, redirect, url_for, flash
import pickle
import pandas as pd
import mysql.connector
from sklearn.metrics.pairwise import cosine_similarity
from preprocessing import preprocess_text
from werkzeug.security import generate_password_hash, check_password_hash

# Flask App
app = Flask(__name__)
app.secret_key = '2805'


# Load model
with open('model.pkl', 'rb') as file:
    df, vectorizer, tfidf_matrix = pickle.load(file)

def get_db_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='jobdatabase'
    )

@app.route('/register', methods=['POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])

        conn = get_db_connection()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
            conn.commit()
            flash('Registrasi berhasil, silakan login.')
            return redirect(url_for('index'))
        except:
            flash('Username sudah terdaftar.')
        finally:
            cur.close()
            conn.close()
    return redirect(url_for('index'))

@app.route('/login', methods=['POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password_input = request.form['password']

        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user and check_password_hash(user['password'], password_input):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Berhasil login.', 'success')  # <-- TAMBAH flash success
            return redirect(url_for('index'))
        else:
            flash('Username atau password salah.')

    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/riwayat')
def riwayat():
    if 'user_id' not in session:
        flash("Anda harus login untuk melihat riwayat.")
        return redirect(url_for('index'))

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM history WHERE user_id = %s ORDER BY created_at DESC", (session['user_id'],))
    riwayat_data = cur.fetchall()
    cur.close()
    conn.close()

    # Parse hasil JSON menjadi Python object untuk ditampilkan
    for entry in riwayat_data:
        entry['hasil'] = pd.read_json(entry['hasil']).to_dict(orient='records')

    return render_template('riwayat.html', riwayat_data=riwayat_data)



# Fungsi rekomendasi
def rekomendasi_pekerjaan(pendidikan, keterampilan, pengalaman, top_n=10):
    # combine_input = f"{pendidikan} {keterampilan} {pengalaman}"
    # input_clean = preprocess_text(combine_input)
    # Memberi bobot lebih besar pada keterampilan
    weighted_input = (
        (pendidikan + " ") * 1 +     # bobot 1x
        (keterampilan + " ") * 3 +   # bobot 3x
        (pengalaman + " ") * 1       # bobot 2x
    )

    input_clean = preprocess_text(weighted_input)
    input_vec = vectorizer.transform([input_clean])
    similarity = cosine_similarity(input_vec, tfidf_matrix)
    indices = similarity[0].argsort()[::-1][:top_n]
    hasil = df.iloc[indices][['nama_pekerjaan','tipe_pekerjaan', 'kategori', 'nama_perusahaan', 'lokasi', 'pendidikan','gaji','tanggung_jawab','keterampilan','kualifikasi','jam_kerja','benefit','link']]
    hasil = hasil.copy()
    hasil['Skor_Kemiripan'] = similarity[0][indices]

    return hasil


@app.route('/', methods=['GET', 'POST'])
def index():
    rekomendasi = None
    if request.method == 'POST':
        pendidikan = request.form['pendidikan']
        keterampilan = request.form['keterampilan']
        pengalaman = request.form['pengalaman']
        jumlah = 10 if 'user_id' in session else 5

        hasil_df = rekomendasi_pekerjaan(pendidikan, keterampilan, pengalaman, top_n=jumlah)
        rekomendasi = hasil_df.to_dict(orient='records')

        # Simpan ke DB jika login
        if 'user_id' in session:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO history (user_id, pendidikan, keterampilan, pengalaman, hasil)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                session['user_id'],
                pendidikan,
                keterampilan,
                pengalaman,
                hasil_df.to_json()
            ))
            conn.commit()
            cur.close()
            conn.close()

    return render_template('index2.html', rekomendasi=rekomendasi)

if __name__ == '__main__':
    app.run(debug=True)
