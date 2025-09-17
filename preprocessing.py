# Text preprocessing function (salin dari kode Anda)
import re
import emoji
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

nltk_stopwords = set(stopwords.words('indonesian'))
sastrawi_factory = StopWordRemoverFactory()
sastrawi_stopwords = set(sastrawi_factory.get_stop_words())
combined_stopwords = nltk_stopwords.union(sastrawi_stopwords)
stemmer = StemmerFactory().create_stemmer()

def remove_emoji(text):
    return emoji.replace_emoji(text, replace='')

def normalize_terms(text):
    text = re.sub(r'\bngoding\b', 'pemrograman', text)
    text = re.sub(r'\bcoding\b', 'pemrograman', text)
    text = re.sub(r'\bbackend\b', 'pengembangan backend', text)
    text = re.sub(r'\bfrontend\b', 'pengembangan antarmuka pengguna', text)

    # Data
    text = re.sub(r'\bdata analyst\b', 'analisis data', text)
    text = re.sub(r'\bbig data\b', 'analisis data', text)
    text = re.sub(r'\bdata engineer\b', 'pengolahan data', text)
    text = re.sub(r'\bstatistik\b', 'analisis data', text)

    # Database
    text = re.sub(r'\bdesain database\b', 'perancangan basis data', text)
    text = re.sub(r'\brelational database\b', 'basis data', text)

    # Pengalaman kerja
    text = re.sub(r'\bmagang\b', 'pengalaman kerja', text)
    text = re.sub(r'\binternship\b', 'pengalaman kerja', text)
    text = re.sub(r'\bstaff IT\b', 'pengalaman kerja', text)
    text = re.sub(r'\bfreelancer\b', 'pekerja lepas', text)
    text = re.sub(r'\bremote\b', 'kerja jarak jauh', text)

    # Desain
    text = re.sub(r'\bdesain grafis\b', 'desainer', text)
    text = re.sub(r'\bui ux\b', 'desain antarmuka pengguna', text)

    # Lainnya
    text = re.sub(r'\bngelas\b', 'pengelasan', text)
    text = re.sub(r'\bbikin pagar\b', 'pembuatan pagar', text)
    text = re.sub(r'\bkanopi\b', 'pembuatan kanopi', text)
    text = re.sub(r'\bmenulis buku\b', 'penulisan', text)
    text = re.sub(r'\bcontent writer\b', 'penulis konten', text)
    return text

def case_folding(text):
    return text.lower()

def remove_special_characters(text):
    text = re.sub(r'\d+', '', text)
    text = re.sub(r'[^\w\s]', '', text)
    text = text.strip()
    text = text.replace('\n', ' ')
    text = re.sub(r'\s+', ' ', text)
    return text

def remove_stopwords(text):
    tokens = word_tokenize(text)
    filtered_tokens = [word for word in tokens if word not in combined_stopwords]
    return " ".join(filtered_tokens)

def stemming_text(text):
    return stemmer.stem(text)

def preprocess_text(text):
    text = case_folding(text)
    text = remove_emoji(text)
    text = remove_special_characters(text)
    text = remove_stopwords(text)
    text = stemming_text(text)
    text = normalize_terms(text)
    return text