from io import BytesIO
from flask import send_file
from reportlab.pdfgen import canvas
from flask import Flask, render_template, request, redirect
from models import db, Mahasiswa
from reportlab.lib.utils import ImageReader

import os
from datetime import datetime
tanggal = datetime.now().strftime("%d-%m-%Y")
from werkzeug.utils import secure_filename

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///dtktm.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

UPLOAD_FOLDER = "static/foto"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

db.init_app(app)

with app.app_context():
    db.create_all()

STRATA = {
    "D3": "03",
    "S1": "10",
    "S2": "20",
    "S3": "30"
}

FAKULTAS = {
    "Fakultas Ilmu Komputer": "01",
    "Fakultas Ekonomi": "02",
    "Fakultas Komunikasi": "03",
    "Fakultas Teknik": "04"
}

PRODI = {

    "Informatika": "11",
    "Sistem Informasi": "12",
    "Teknik Komputer": "13",
    "Kecerdasan Tiruan": "14",

    "Manajemen": "21",
    "Akuntansi": "22",
    "Saham dan Bisnis": "23",

    "Hubungan Internasional": "31",
    "Public Relation": "32",
    "Desain Komunikasi Visual": "33",

    "Elektronik": "41",
    "Robotika": "42",
    "Industri": "43",
    "Teknik Desain": "44",
    "Arsitek": "45"

}


def generate_nim(strata, fakultas, prodi):

    tahun = str(datetime.now().year)

    kode_strata = STRATA[strata]

    kode_fakultas = FAKULTAS[fakultas]

    kode_prodi = PRODI[prodi]

    nomor = str(Mahasiswa.query.count() + 1).zfill(5)

    return tahun + kode_strata + kode_fakultas + kode_prodi + nomor

@app.route("/")
def home():
    return render_template("home.html")
@app.route("/daftar")
def daftar():
    return render_template("daftar.html")


@app.route("/simpan", methods=["POST"])
def simpan():

    nama = request.form["nama"].strip()
    tempat_lahir = request.form["tempat_lahir"].strip()
    tanggal_lahir = request.form["tanggal_lahir"]
    alamat = request.form["alamat"].strip()
    jenis_kelamin = request.form["jenis_kelamin"]
    strata = request.form["strata"]
    fakultas = request.form["fakultas"]
    prodi = request.form["prodi"]

    foto = request.files["foto"]

    if nama == "":
        return "<h3>Nama wajib diisi!</h3>"

    if tempat_lahir == "":
        return "<h3>Tempat lahir wajib diisi!</h3>"

    if tanggal_lahir == "":
        return "<h3>Tanggal lahir wajib diisi!</h3>"

    if alamat == "":
        return "<h3>Alamat wajib diisi!</h3>"

    if jenis_kelamin == "":
        return "<h3>Jenis kelamin wajib dipilih!</h3>"

    if strata == "":
        return "<h3>Strata wajib dipilih!</h3>"

    if fakultas == "":
        return "<h3>Fakultas wajib dipilih!</h3>"

    if prodi == "":
        return "<h3>Program Studi wajib dipilih!</h3>"

    if foto.filename == "":
        return "<h3>Foto wajib diupload!</h3>"

    filename = secure_filename(foto.filename)

    foto.save(
        os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )
    )

    nim = generate_nim(
        strata,
        fakultas,
        prodi
    )

    mahasiswa = Mahasiswa(

        nim=nim,

        nama=nama,

        tempat_lahir=tempat_lahir,

        tanggal_lahir=tanggal_lahir,

        alamat=alamat,

        jenis_kelamin=jenis_kelamin,

        foto=filename,

        strata=strata,

        kode_strata=STRATA[strata],

        fakultas=fakultas,

        kode_fakultas=FAKULTAS[fakultas],

        prodi=prodi,

        kode_prodi=PRODI[prodi]

    )

    db.session.add(mahasiswa)

    db.session.commit()

    return redirect("/mahasiswa")


@app.route("/mahasiswa")
def mahasiswa():

    data = Mahasiswa.query.all()

    return render_template(
        "mahasiswa.html",
        data=data
    )


@app.route("/edit/<int:id>")
def edit(id):

    mahasiswa = Mahasiswa.query.get_or_404(id)

    return render_template(
        "edit_mahasiswa.html",
        mahasiswa=mahasiswa
    )


@app.route("/update/<int:id>", methods=["POST"])
def update(id):

    mahasiswa = Mahasiswa.query.get_or_404(id)

    nama = request.form["nama"].strip()
    tempat_lahir = request.form["tempat_lahir"].strip()
    tanggal_lahir = request.form["tanggal_lahir"]
    alamat = request.form["alamat"].strip()
    if nama == "":
        return "<h3>Nama wajib diisi!</h3>"

    if tempat_lahir == "":
        return "<h3>Tempat lahir wajib diisi!</h3>"

    if tanggal_lahir == "":
        return "<h3>Tanggal lahir wajib diisi!</h3>"

    if alamat == "":
        return "<h3>Alamat wajib diisi!</h3>"

    mahasiswa.nama = nama

    mahasiswa.tempat_lahir = tempat_lahir

    mahasiswa.tanggal_lahir = tanggal_lahir

    mahasiswa.alamat = alamat

    db.session.commit()

    return redirect("/mahasiswa")


@app.route("/hapus/<int:id>")
def hapus(id):

    mahasiswa = Mahasiswa.query.get_or_404(id)

    db.session.delete(mahasiswa)

    db.session.commit()

    return redirect("/mahasiswa")


@app.route("/ktm/<int:id>")
def ktm(id):

    mahasiswa = Mahasiswa.query.get_or_404(id)

    return render_template(
        "ktm.html",
        mahasiswa=mahasiswa
    )

@app.route("/pdf/<int:id>")
def pdf(id):

    mahasiswa = Mahasiswa.query.get_or_404(id)
    foto_path = os.path.join(
    app.config["UPLOAD_FOLDER"],
    mahasiswa.foto
)

    buffer = BytesIO()

    p = canvas.Canvas(buffer)

    p.setFont("Helvetica-Bold",18)

    p.drawString(170,800,"KARTU TANDA MAHASISWA")

    p.setFont("Helvetica",12)

    p.drawString(50,740,"NIM : "+mahasiswa.nim)

    p.drawString(50,715,"Nama : "+mahasiswa.nama)

    p.drawString(50,690,"Fakultas : "+mahasiswa.fakultas)

    p.drawString(50,665,"Program Studi : "+mahasiswa.prodi)

    p.drawString(50,640,"Tempat Lahir : "+mahasiswa.tempat_lahir)

    p.drawString(50,615,"Tanggal Lahir : "+mahasiswa.tanggal_lahir)

    if os.path.exists(foto_path):

        p.drawImage(

        ImageReader(foto_path),

        380,
        620,

        width=120,

        height=150

        )

    p.save()

    buffer.seek(0)

    return send_file(

        buffer,

        as_attachment=True,

        download_name="KTM.pdf",

        mimetype="application/pdf"

    )


if __name__ == "__main__":
    app.run(debug=True)