from flask import Flask, render_template, request, send_file
from google.oauth2.service_account import Credentials
from datetime import datetime
from zoneinfo import ZoneInfo

import gspread
import qrcode
import io
import os
import json


app = Flask(__name__)


SPREADSHEET_ID = os.environ.get(
    "SPREADSHEET_ID",
    "1QHwLxoPoajdA-iwqUhApYKQkS-doO8ltxXgQ_5_VuG4"
)


BASE_URL = os.environ.get(
    "BASE_URL",
    "http://127.0.0.1:5000"
)


SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets"
]


def koneksi_google_sheet():

    google_credentials = os.environ.get(
        "GOOGLE_CREDENTIALS"
    )

    if google_credentials:

        data_credentials = json.loads(
            google_credentials
        )

        credentials = Credentials.from_service_account_info(
            data_credentials,
            scopes=SCOPES
        )

    else:

        credentials = Credentials.from_service_account_file(
            "service_account.json",
            scopes=SCOPES
        )

    client = gspread.authorize(credentials)

    spreadsheet = client.open_by_key(
        SPREADSHEET_ID
    )

    return spreadsheet


def get_waktu():

    sekarang = datetime.now(
        ZoneInfo("Asia/Jakarta")
    )

    tanggal = sekarang.strftime("%d/%m/%Y")

    jam = sekarang.strftime("%H:%M:%S")

    return tanggal, jam


@app.route("/")
def index():

    spreadsheet = koneksi_google_sheet()

    sheet_anggota = spreadsheet.worksheet(
        "Anggota"
    )

    anggota = sheet_anggota.col_values(1)

    if anggota:

        anggota = anggota[1:]

    return render_template(
        "index.html",
        anggota=anggota
    )


@app.route("/absen", methods=["POST"])
def absen():

    nama = request.form.get("nama")

    if not nama:

        return "Nama tidak ditemukan", 400


    spreadsheet = koneksi_google_sheet()

    sheet_absensi = spreadsheet.worksheet(
        "Absensi"
    )


    tanggal, jam = get_waktu()


    data_absensi = sheet_absensi.get_all_records()


    for data in data_absensi:

        nama_data = str(
            data.get("Nama", "")
        ).strip().lower()

        tanggal_data = str(
            data.get("Tanggal", "")
        ).strip()


        if (
            nama_data == nama.strip().lower()
            and
            tanggal_data == tanggal
        ):

            return render_template(
                "hasil.html",
                status="sudah",
                nama=nama,
                tanggal=tanggal,
                jam=data.get("Jam", "-")
            )


    sheet_absensi.append_row([
        tanggal,
        jam,
        nama,
        "Hadir"
    ])


    return render_template(
        "hasil.html",
        status="berhasil",
        nama=nama,
        tanggal=tanggal,
        jam=jam
    )


@app.route("/qr")
def qr():

    img = qrcode.make(
        BASE_URL
    )

    buffer = io.BytesIO()

    img.save(
        buffer,
        format="PNG"
    )

    buffer.seek(0)


    return send_file(
        buffer,
        mimetype="image/png"
    )


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=True
    )