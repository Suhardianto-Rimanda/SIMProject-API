migration database : flask db migrate 
running : python3 run.py (macos/linux)
running : python run.py (windows)

## File .env

`SECRET_KEY` dan `JWT_SECRET_KEY` wajib diisi, kalau kosong aplikasi tidak mau menyala.
Buat nilai yang berbeda untuk masing-masing dengan perintah ini:

    python -c "import secrets; print(secrets.token_hex(32))"

    SECRET_KEY=
    JWT_SECRET_KEY=
    DATABASE_URL=

Mode debug mati secara bawaan. Untuk menyalakannya di komputer sendiri, tambahkan
`FLASK_DEBUG=1`. Jangan dipakai di server, karena halaman galatnya menampilkan isi kode.

## Database

Buat database kosong, isi `DATABASE_URL`, lalu buat semua tabelnya dengan:

    flask --app run db upgrade

Perintah yang sama dipakai untuk memperbarui database yang sudah berisi.

## Admin pertama

`/auth/register` hanya bisa dipakai admin. Buat admin pertama dari terminal:

    flask --app run auth create-admin

## Tes

    python -m unittest discover tests
