FROM python:3.11-slim

LABEL maintainer="SendGrid SMTP Tester"
LABEL description="Web tool to test SendGrid SMTP API keys"

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8080

# Non-root user for security
RUN adduser --disabled-password --gecos '' appuser && chown -R appuser /app
USER appuser

CMD ["python", "app.py"]
