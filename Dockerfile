FROM python:3.10-slim-buster

# Install FFmpeg and essential tools
RUN apt-get update && apt-get install -y ffmpeg gcc python3-dev

WORKDIR /app
COPY . .

# Install Python dependencies
RUN pip3 install --no-cache-dir -r requirements.txt

# Run the bot
CMD ["python3", "main.py"]