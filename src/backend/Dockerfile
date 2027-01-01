FROM python:3.13-slim
WORKDIR /srv
ENV PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN DJANGO_SECRET_KEY=only-for-build python manage.py collectstatic --noinput
RUN useradd --no-create-home service
USER service
EXPOSE 8000
# Threads: a browser keeps idle connections open, and each one would block a whole worker.
# No keep-alive: gunicorn closed reused connections just as the next request arrived.
CMD ["gunicorn", "config.wsgi", "--bind", "0.0.0.0:8000", "--workers", "3", "--threads", "4", \
     "--keep-alive", "0", "--no-control-socket"]
