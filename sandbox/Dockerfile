FROM python:3.11-alpine

RUN pip install requests --no-cache-dir

WORKDIR /sandbox

COPY virtunode.py /sandbox/virtunode.py

CMD ["python3", "/sandbox/script.py"]
