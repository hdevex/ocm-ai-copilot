# Stage 1: Build stage with dependencies
FROM python:3.11-slim as builder

# Set working directory
WORKDIR /usr/src/app

# Set environment variables to ensure clean runs
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Install dependencies
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /usr/src/app/wheels -r requirements.txt

# Stage 2: Final production image
FROM python:3.11-slim

# Create a non-root user for security best practices
RUN addgroup --system app && adduser --system --group app

WORKDIR /home/app
COPY --from=builder /usr/src/app/wheels /wheels
COPY ./src/ /home/app/

# Install dependencies from the pre-built wheels
RUN pip install --no-cache /wheels/*

# Change ownership of the app directory to our new user
RUN chown -R app:app /home/app

# Switch to the non-root user
USER app

# Command to run the application using uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]