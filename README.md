# Course Notice Board - Stage 1 (Virtual Machine)

Flask web app + PostgreSQL, served by Nginx (reverse proxy) on Kali Linux (VMware).
Demo credentials only, no real data.

## 1. Install packages
    sudo apt update
    sudo apt install -y nginx python3-venv python3-pip postgresql

## 2. Database
    sudo systemctl enable --now postgresql@18-main
    sudo -u postgres psql
Then in psql:

    CREATE USER nb_user WITH PASSWORD 'nb_pass';
    ALTER DATABASE template1 REFRESH COLLATION VERSION;   -- needed on Kali after updates
    CREATE DATABASE noticeboard OWNER nb_user;
    \c noticeboard
    CREATE TABLE notices (id SERIAL PRIMARY KEY, title TEXT NOT NULL,
      content TEXT NOT NULL, created_at TIMESTAMP DEFAULT now());
    GRANT ALL ON notices TO nb_user;
    GRANT ALL ON SEQUENCE notices_id_seq TO nb_user;

## 3. App
    cd ~/notice-board
    python3 -m venv venv && source venv/bin/activate
    pip install -r requirements.txt

## 4. Run as a service (starts on boot)
Create /etc/systemd/system/noticeboard.service (see repo), then:

    sudo systemctl daemon-reload
    sudo systemctl enable --now noticeboard

## 5. Nginx
Config at /etc/nginx/sites-available/noticeboard (proxy_pass to 127.0.0.1:8000).

    sudo ln -sf /etc/nginx/sites-available/noticeboard /etc/nginx/sites-enabled/noticeboard
    sudo rm -f /etc/nginx/sites-enabled/default
    sudo nginx -t && sudo systemctl enable --now nginx

## 6. Test
Open http://localhost/ , add a notice, reboot the VM, and check it is still there.

## Troubleshooting
- 500 error: run `pg_lsclusters`; the cluster must be `online`.
- 502 error: run `sudo systemctl status noticeboard`.

# Stage 2 (Containers with Docker)

Same app in two containers on one network, data kept in a Volume.

    docker build -t noticeboard-app .
    docker network create nb-net
    docker volume create nb-data
    docker run -d --name nb-db --network nb-net \
      -e POSTGRES_USER=nb_user -e POSTGRES_PASSWORD=nb_pass -e POSTGRES_DB=noticeboard \
      -v nb-data:/var/lib/postgresql postgres:18
    docker exec -i nb-db psql -U nb_user -d noticeboard -c "CREATE TABLE IF NOT EXISTS notices (id SERIAL PRIMARY KEY, title TEXT NOT NULL, content TEXT NOT NULL, created_at TIMESTAMP DEFAULT now());"
    docker run -d --name nb-app --network nb-net -p 8080:8000 \
      -e DB_HOST=nb-db -e DB_USER=nb_user -e DB_PASSWORD=nb_pass -e DB_NAME=noticeboard \
      noticeboard-app

Open http://localhost:8080. Volume test: `docker rm -f nb-db`, run the nb-db command again
with the same Volume (do not recreate the table) and the notices are still there.
