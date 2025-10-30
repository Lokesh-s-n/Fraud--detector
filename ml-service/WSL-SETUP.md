# WSL Setup Guide for Fraud Detection ML Microservice

This guide will help you set up the fraud detection microservice in WSL (Windows Subsystem for Linux), which provides better support for Redis and MongoDB.

## Prerequisites

1. **WSL 2** installed on Windows
2. **Ubuntu** or another Linux distribution in WSL
3. **Windows Terminal** (recommended for better experience)

## Quick Setup

### Option 1: Automated Setup (Recommended)

1. **Open WSL terminal** and navigate to the project:
   ```bash
   cd /mnt/c/Users/Dell/Desktop/FRAUD/fraud-detector/ml-service
   ```

2. **Run the setup script**:
   ```bash
   chmod +x setup-wsl.sh
   ./setup-wsl.sh
   ```

3. **Start the service**:
   ```bash
   ./run-wsl.sh
   ```

### Option 2: Docker in WSL

1. **Install Docker in WSL**:
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   sudo usermod -aG docker $USER
   ```

2. **Start services with Docker**:
   ```bash
   docker-compose -f docker-compose-wsl.yml up -d
   ```

3. **Run the Python service**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python app.py
   ```

## Manual Setup

If you prefer to set up everything manually:

### 1. Install System Dependencies

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-pip python3-venv redis-server mongodb curl wget git build-essential
```

### 2. Start Services

```bash
# Start Redis
sudo systemctl start redis-server
sudo systemctl enable redis-server

# Start MongoDB
sudo systemctl start mongodb
sudo systemctl enable mongodb
```

### 3. Verify Services

```bash
# Test Redis
redis-cli ping
# Should return: PONG

# Test MongoDB
mongosh --eval "db.adminCommand('ping')"
# Should return: { ok: 1 }
```

### 4. Set Up Python Environment

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create directories
mkdir -p models logs
```

### 5. Run the Service

```bash
python app.py
```

## Testing the Service

### Generate Test Data

```bash
# Generate 50 transactions with 20% fraud ratio
python test_data_generator.py --count 50 --fraud-ratio 0.2

# Generate transactions continuously
python test_data_generator.py --continuous --interval 2.0
```

### Check MongoDB Data

```bash
# Connect to MongoDB
mongosh

# Switch to fraud detection database
use fraud_detection

# View fraud detections
db.fraud_detections.find().limit(5).pretty()

# View transactions
db.transactions.find().limit(5).pretty()

# Count fraud cases
db.fraud_detections.countDocuments({"prediction.is_fraud": true})
```

## WSL-Specific Considerations

### File System Performance

- **WSL 2** provides better performance than WSL 1
- Store project files in the WSL file system (`/home/username/`) for better performance
- Avoid storing in `/mnt/c/` for intensive I/O operations

### Network Access

- Services running in WSL are accessible from Windows
- Redis: `localhost:6379`
- MongoDB: `localhost:27017`
- You can connect from Windows applications

### Memory and CPU

- WSL 2 uses dynamic memory allocation
- Monitor resource usage with `htop` or `top`
- Adjust WSL memory limits in `.wslconfig` if needed

## Troubleshooting

### Redis Issues

```bash
# Check Redis status
sudo systemctl status redis-server

# Restart Redis
sudo systemctl restart redis-server

# Check Redis logs
sudo journalctl -u redis-server
```

### MongoDB Issues

```bash
# Check MongoDB status
sudo systemctl status mongodb

# Restart MongoDB
sudo systemctl restart mongodb

# Check MongoDB logs
sudo journalctl -u mongodb
```

### Python Issues

```bash
# Check Python version
python3 --version

# Recreate virtual environment
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Permission Issues

```bash
# Fix script permissions
chmod +x *.sh

# Fix directory permissions
chmod 755 models logs
```

## Performance Optimization

### WSL Configuration

Create or edit `~/.wslconfig` in Windows:

```ini
[wsl2]
memory=4GB
processors=2
swap=2GB
```

### Service Optimization

```bash
# Increase Redis memory limit
sudo nano /etc/redis/redis.conf
# Add: maxmemory 256mb
# Add: maxmemory-policy allkeys-lru

# Restart Redis
sudo systemctl restart redis-server
```

## Development Workflow

### Using VS Code with WSL

1. Install the **WSL extension** in VS Code
2. Open the project in WSL: `code .`
3. Use the integrated terminal for running commands

### Git Configuration

```bash
# Configure Git in WSL
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Clone or work with repositories
git clone <repository-url>
```

## Monitoring and Logs

### View Service Logs

```bash
# Application logs
tail -f fraud_detection.log

# System logs
sudo journalctl -f

# Docker logs (if using Docker)
docker-compose -f docker-compose-wsl.yml logs -f
```

### Performance Monitoring

```bash
# System resources
htop

# Network connections
netstat -tulpn

# Disk usage
df -h
```

## Security Considerations

### Firewall

```bash
# Check firewall status
sudo ufw status

# Allow specific ports
sudo ufw allow 6379  # Redis
sudo ufw allow 27017 # MongoDB
```

### Service Security

- Change default MongoDB credentials
- Use Redis AUTH if needed
- Limit network access to localhost only

## Backup and Recovery

### MongoDB Backup

```bash
# Create backup
mongodump --db fraud_detection --out /backup/$(date +%Y%m%d)

# Restore backup
mongorestore --db fraud_detection /backup/20240115/fraud_detection
```

### Redis Backup

```bash
# Redis automatically creates snapshots
# Manual backup
redis-cli BGSAVE
```

This WSL setup provides a robust environment for running the fraud detection microservice with full support for Redis and MongoDB.

