## Penjelasan Aplikasi
Aplikasi ini memanfaatkan pendekatan event-driven untuk melakukan operasi CRUD sederhana terhadap objek 'produk' secara asinkronus. Sebagai contoh, setelah user membuat suatu produk baru di form frontend, sistem akan mengirimkan http request. Lalu, dalam `products/views`, request tersebut akan mengirimkan event pembuatan produk baru ke dalam RabbitMQ. Lalu, menggunakan bantuan _Celery_, event ini akan ditangani dalam `inventory/tasks` untuk menyimpan produk baru ke dalam database. Selama pemrosesan event tersebut, halaman frontend akan langsung menampilkan data baru di list dalam status pending (diberikan highlight warna abu-abu, tombol edit & delete dimatikan). 
<img width="1302" height="604" alt="Screenshot 2026-03-13 174454" src="https://github.com/user-attachments/assets/3f57e9a0-58df-4059-bab8-a89765bbe5e8" />
Setelah _Celery_ selesai memproses event tersebut, ia akan mengirimkan message via Websocket (yang memanfaatkan Redis) ke sisi frontend untuk mengkonfirmasi pemrosesan produk baru (pengiriman message dilakukan di `inventory/consumers`). Hal ini akan mengubah status display dari produk tersebut (highlight abu-abu dimatikan, tombol edit & delete diaktifkan).

Pendekatan event-driven ini sedikit berbeda dengan request-response pada umumnya. Jika semisalnya sisi inventory sebagai consumer dimatikan (dengan tidak mengaktifkan Celery), maka operasi CRUD yang dilakukan akan tetap disimpan dalam queue RabbitMQ, dan produk yang bersangkutan akan tetap memiliki status pending di frontend. Operasi tersebut baru akan dijalankan setelah consumer diaktifkan kembali.


## Catatan
Untuk menjalankan aplikasi ini, ketiga command berikut perlu dijalankan secara bersamaan:
- Command untuk membuat instance RabbitMQ dan Redis di dalam Docker
```
docker-compose up -d
```
- Command untuk mengaktifkan server Django
```
python manage.py runserver
```
- Command untuk mengaktifkan consumer (Celery)
```
celery -A inventorymanager worker -Q inventory_queue --loglevel=info --pool=solo
```


## Penggunaan AI
AI LLM (Gemini) digunakan dalam proses pembuatan aplikasi ini.
