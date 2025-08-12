# Docker Compose Deployment Guide for TubeScribe

This guide will help you deploy TubeScribe directly on your server using Docker Compose.

## Prerequisites

- Docker and Docker Compose installed on your server
- At least 1GB RAM available
- Ports 5000 available (or configure different port)
- Git installed (to clone the repository)

## Quick Start

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd TubeScribe
```

### 2. Build and Start the Application

```bash
# Build and start in detached mode
docker-compose up -d --build

# Check if the container is running
docker-compose ps

# View logs
docker-compose logs -f tubescribe
```

### 3. Access Your Application

Your TubeScribe API will be available at:
- `http://your-server-ip:5000`
- `http://localhost:5000` (if running locally)

## Configuration Options

### Environment Variables

You can customize the deployment by modifying the `docker-compose.yml` file or creating a `.env` file:

```bash
# .env file (optional)
FLASK_ENV=production
PYTHONUNBUFFERED=1
```

### Port Configuration

To change the port, modify the `docker-compose.yml`:

```yaml
ports:
  - "8080:5000"  # External port 8080, internal port 5000
```

### Resource Limits

The current configuration sets:
- Memory limit: 512MB
- Memory reservation: 256MB

Adjust these based on your server capacity:

```yaml
deploy:
  resources:
    limits:
      memory: 1G      # Increase if needed
    reservations:
      memory: 512M    # Increase if needed
```

## Production Considerations

### 1. Reverse Proxy Setup (Recommended)

For production, use a reverse proxy like Nginx:

```nginx
# /etc/nginx/sites-available/tubescribe
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 2. SSL Certificate

Use Let's Encrypt with Certbot:

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### 3. Firewall Configuration

```bash
# Allow HTTP and HTTPS
sudo ufw allow 80
sudo ufw allow 443

# If accessing directly (not recommended for production)
sudo ufw allow 5000
```

## Management Commands

### Start/Stop Services

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Restart services
docker-compose restart

# Stop and remove containers, networks, and volumes
docker-compose down -v
```

### View Logs

```bash
# View all logs
docker-compose logs

# Follow logs in real-time
docker-compose logs -f

# View logs for specific service
docker-compose logs tubescribe
```

### Update Application

```bash
# Pull latest code
git pull origin main

# Rebuild and restart
docker-compose up -d --build

# Clean up old images
docker image prune -f
```

### Health Monitoring

```bash
# Check container health
docker-compose ps

# View health check logs
docker inspect tubescribe_tubescribe_1 | grep Health -A 10
```

## API Endpoints

Once deployed, your API will provide:

- `GET/POST /api/transcript` - Get transcript for a video
- `GET/POST /api/transcript/full` - Get full transcript text
- `GET /api/transcript/list/<video_id>` - List available transcripts
- `GET /` - API documentation and testing interface

## Troubleshooting

### Common Issues

1. **Container won't start**:
   ```bash
   docker-compose logs tubescribe
   ```

2. **Port already in use**:
   ```bash
   sudo netstat -tulpn | grep :5000
   # Kill the process or change port in docker-compose.yml
   ```

3. **Memory issues**:
   ```bash
   # Check system resources
   free -h
   docker stats
   ```

4. **Health check failing**:
   ```bash
   # Test manually
   curl http://localhost:5000/
   ```

### Log Management

Logs are automatically rotated:
- Maximum size: 10MB per file
- Maximum files: 3
- Total log storage: ~30MB

### Backup

Since TubeScribe is stateless, backup only includes:
- Application code (Git repository)
- Configuration files
- Any custom modifications

## Security Best Practices

1. **Use a reverse proxy** (Nginx/Apache) instead of direct access
2. **Enable SSL/TLS** with proper certificates
3. **Configure firewall** to restrict access
4. **Regular updates** of Docker images and dependencies
5. **Monitor logs** for suspicious activity
6. **Use non-root user** (already configured in Dockerfile)

## Scaling

For high traffic, consider:

1. **Multiple instances**:
   ```yaml
   deploy:
     replicas: 3
   ```

2. **Load balancer** (Nginx, HAProxy)
3. **Container orchestration** (Docker Swarm, Kubernetes)

## Support

For issues:
1. Check the logs first
2. Verify system resources
3. Test API endpoints manually
4. Review this documentation