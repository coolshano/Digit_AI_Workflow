FROM python:3.11

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt
RUN pip uninstall -y opencv-python opencv-python-headless || true
RUN pip install --no-cache-dir opencv-python-headless

COPY . .

CMD ["python", "worker.py"]