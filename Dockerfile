FROM python:3.10-slim-bullseye

WORKDIR /app

RUN apt-get update && apt-get install -y coreutils passwd python3 sudo 

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# yalandan user input koyuyoruz
RUN mkdir -p /app/servers/user_sevval_cubuk &&  mkdir -p /app/servers/user_ecem_cubuk

# shell aldıktan sonra bakılacak "gizli" dosya
RUN echo "[database]" > /app/secret_conf.ini && \ 
    echo "user = root" >> /app/secret_conf.ini && \ 
    echo "password = ins4n3ly_s3cr3t_p4ssw0rd!" >> /app/secret_conf.ini


# veritabanı oluştur
RUN python3 create_db.py

# roota kaçmak için
RUN echo "root:ins4n3ly_s3cr3t_p4ssw0rd!" | chpasswd

# interaktif terminal desteği (TTY)
#ENV TERM xterm

RUN chown -R www-data:www-data /app
USER www-data

EXPOSE 5000

# gunicorn ile uyg başlat
CMD ["gunicorn","--bind","0.0.0.0:5000","app:app"]
