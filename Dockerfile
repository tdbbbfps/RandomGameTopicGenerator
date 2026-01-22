FROM python:3.13-slim
WORKDIR /app
COPY . /app
ENV PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "src/app.py", "--server.address=0.0.0.0", "--server.port=8501"]