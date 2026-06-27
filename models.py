from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Mahasiswa(db.Model):
    __tablename__ = "mahasiswa"

    id = db.Column(db.Integer, primary_key=True)
    nim = db.Column(db.String(15), unique=True)
    nama = db.Column(db.String(100))
    tempat_lahir = db.Column(db.String(50))
    tanggal_lahir = db.Column(db.String(20))
    alamat = db.Column(db.Text)
    jenis_kelamin = db.Column(db.String(20))
    foto = db.Column(db.String(100))
    strata = db.Column(db.String(50))
    kode_strata = db.Column(db.String(2))
    fakultas = db.Column(db.String(100))
    kode_fakultas = db.Column(db.String(2))
    prodi = db.Column(db.String(100))
    kode_prodi = db.Column(db.String(2))