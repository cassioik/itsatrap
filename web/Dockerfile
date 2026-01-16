# Frontend - Link Checker
FROM nginx:alpine

# Copia arquivos estáticos
COPY index.html /usr/share/nginx/html/
COPY styles.css /usr/share/nginx/html/
COPY app.js /usr/share/nginx/html/

# Copia configuração nginx customizada
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
