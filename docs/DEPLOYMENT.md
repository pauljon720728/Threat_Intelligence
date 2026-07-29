# Production Deployment Guide

This platform is fully containerized and orchestration is managed via `docker-compose.yml`. 

## Server Requirements
Due to the heavy natural language processing (NLP) and Deep Learning models used in the backend, the target server MUST have adequate resources.
- **Minimum RAM**: 8GB (16GB Highly Recommended)
- **Minimum CPU**: 4 vCPUs
- **Storage**: 20GB+ (For the database and the Hugging Face model cache).

## Deployment Steps
1. Clone the repository to your production server.
2. Rename `.env.example` to `.env` and strictly configure:
   - `POSTGRES_USER` and `POSTGRES_PASSWORD`
   - `SECRET_KEY` (Generate a strong 256-bit hash)
   - `FRONTEND_URL` (Set this to your production domain to strictly limit CORS)
   - `ENVIRONMENT=production`
3. Run the stack in detached mode:
   `docker-compose up -d --build`
4. The Nginx reverse proxy will map the services to port `80`.

## Model Caching
The `docker-compose.yml` mounts a persistent volume `huggingface_cache` to `/root/.cache/huggingface`. This ensures that the massive AI models are only downloaded once during the initial container startup, and are instantly available on subsequent reboots.

## SSL/TLS
In a true production environment, you should secure Nginx with an SSL certificate. We recommend using `certbot` to generate a Let's Encrypt certificate and mounting it into the Nginx container, updating `nginx.conf` to listen on port `443` and handling the HTTPS termination.
