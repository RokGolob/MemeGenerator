# Osnovna python slika
FROM python:3.14-slim

# Delovna mapa v vsebniku
WORKDIR /app

# Namestitev pisav
RUN apt-get update && apt-get install -y fonts-dejavu-core && rm -rf /var/lib/apt/lists/*

# Kopiranje datoteke
COPY requirements.txt .

# Namestitev knjiznic
RUN pip install --no-cache-dir -r requirements.txt

# Kopiranje projekta
COPY . .

# Namestitev vrat
ENV PORT=5000
EXPOSE 5000

# Zagon aplikacije

CMD ["python", "app.py"]