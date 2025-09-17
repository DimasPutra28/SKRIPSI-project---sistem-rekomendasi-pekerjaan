from flask import Flask, render_template, request
import pickle
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from preprocessing import preprocess_text


# Load model
with open('model.pkl', 'rb') as file:
    df, vectorizer, tfidf_matrix = pickle.load(file)


# Fungsi rekomendasi
def rekomendasi_pekerjaan(pendidikan, keterampilan, pengalaman, top_n=10):
    combine_input = f"{pendidikan} {keterampilan} {pengalaman}"
    input_clean = preprocess_text(combine_input)
    input_vec = vectorizer.transform([input_clean])
    similarity = cosine_similarity(input_vec, tfidf_matrix)
    indices = similarity[0].argsort()[::-1][:top_n]
    hasil = df.iloc[indices][['nama_pekerjaan','tipe_pekerjaan', 'kategori', 'nama_perusahaan', 'lokasi', 'pendidikan','gaji','tanggung_jawab','keterampilan','kualifikasi','jam_kerja','benefit','link']]
    hasil['Skor_Kemiripan'] = similarity[0][indices]
    return hasil

# Flask App
app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    rekomendasi = None
    if request.method == 'POST':
        pendidikan = request.form['pendidikan']
        keterampilan = request.form['keterampilan']
        pengalaman = request.form['pengalaman']
        hasil = rekomendasi_pekerjaan(pendidikan, keterampilan, pengalaman)
        rekomendasi = hasil.to_dict(orient='records')
    return render_template('index.html', rekomendasi=rekomendasi)

if __name__ == '__main__':
    app.run(debug=True)
