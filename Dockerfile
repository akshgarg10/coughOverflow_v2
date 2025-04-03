FROM python:latest

# Install pipx 
RUN apt-get update && apt-get install -y pipx 
RUN pipx ensurepath 
 
# Install poetry 
RUN pipx install poetry

# Setting the working directory 
WORKDIR /app 
 
# Install poetry dependencies 
COPY pyproject.toml ./ 
RUN pipx run poetry install --no-root

COPY cough_overflow cough_overflow

CMD ["bash", "-c", "sleep 10 && pipx run poetry run flask --app cough_overflow run \ 
   --host 0.0.0.0 --port 8080"]