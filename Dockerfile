# Use official Python image as base
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    libcairo2 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libgdk-pixbuf-2.0-0 \
    libffi-dev \
    shared-mime-info \
    libgirepository1.0-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -

# Add Poetry to PATH
ENV PATH="/root/.local/bin:$PATH"

# Tailwind CSS standalone: sin Node, sin npm y sin CDN. Se descarga y se
# verifica el checksum en el build; el binario no se versiona en git.
# Version y hash en tools/tailwind/VERSION.
ARG TAILWIND_VERSION=4.3.5
ARG TAILWIND_SHA256=e47695cee3f0d90623a91f3939b08bdee610eb5ad99340adff9d4145b284d6cc
RUN curl -sSL -o /usr/local/bin/tailwindcss \
      "https://github.com/tailwindlabs/tailwindcss/releases/download/v${TAILWIND_VERSION}/tailwindcss-linux-x64" \
    && echo "${TAILWIND_SHA256}  /usr/local/bin/tailwindcss" | sha256sum -c - \
    && chmod +x /usr/local/bin/tailwindcss \
    && tailwindcss --help >/dev/null \
    && echo "tailwindcss ${TAILWIND_VERSION} instalado"

# Set work directory
WORKDIR /app

# Copy only requirements.txt to cache dependencies
COPY requirements.txt /app/requirements.txt

# Upgrade pip and install dependencies from requirements.txt
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Copy project files
COPY . /app/

# Entrypoint: migraciones y arranque del servidor
RUN chmod +x /app/entrypoint.sh

# Expose port 8000 for Django default
EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]
