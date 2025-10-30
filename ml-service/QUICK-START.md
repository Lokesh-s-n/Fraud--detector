# Quick Start Guide - Fraud Detection ML Microservice

## 🚀 How to Run This Project

### Option 1: WSL with Docker (Recommended - Easiest)

1. **Open WSL Terminal** (PowerShell: `wsl`)

2. **Navigate to project**:
   ```bash
   cd /mnt/c/Users/Dell/Desktop/FRAUD/fraud-detector/ml-service
   ```

3. **Start everything with Docker**:
   ```bash
   docker-compose -f docker-compose-wsl.yml up -d
   ```

4. **Check if it's running**:
   ```bash
   docker-compose -f docker-compose-wsl.yml ps
   ```

5. **Generate test transactions**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python test_data_generator.py --count 20
   ```

6. **View logs**:
   ```bash
   docker-compose -f docker-compose-wsl.yml logs -f ml-service
   ```

7. **Stop everything**:
   ```bash
   docker-compose -f docker-compose-wsl.yml down
   ```

---

### Option 2: WSL without Docker (Native Services)

1. **Open WSL Terminal**

2. **Navigate to project**:
   ```bash
   cd /mnt/c/Users/Dell/Desktop/FRAUD/fraud-detector/ml-service
   ```

3. **Run setup script**:
   ```bash
   chmod +x setup-wsl.sh
   ./setup-wsl.sh
   ```

4. **Start the service**:
   ```bash
   ./run-wsl.sh
   ```

5. **In another terminal, generate test data**:
   ```bash
   cd /mnt/c/Users/Dell/Desktop/FRAUD/fraud-detector/ml-service
   source venv/bin/activate
   python test_data_generator.py --count 20
   ```

---

### Option 3: Windows PowerShell (Use Docker)

1. **Open PowerShell as Administrator**

2. **Install Docker Desktop** (if not installed):
   - Download from: https://www.docker.com/products/docker-desktop/
   - Follow installation instructions

3. **Navigate to project**:
   ```powershell
   cd C:\Users\Dell\Desktop\FRAUD\fraud-detector\ml-service
   ```

4. **Start everything**:
   ```powershell
   docker-compose up -d
   ```

5. **Generate test data** (in Python):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python test_data_generator.py --count 20
   ```

6. **View logs**:
   ```powershell
   docker-compose logs -f ml-service
   ```

---

## 📋 What Each Component Does

### 🐳 Docker Compose Services

1. **Redis Container** (fraud_redis)
   - Stores transaction queue
   - Port: 6379
   - Used by ML service to receive transactions

2. **MongoDB Container** (fraud_mongodb)
   - Stores fraud detection results
   - Stores transaction history
   - Port: 27017
   - Credentials: admin/password

3. **ML Service Container** (fraud_ml_service)
   - Python application with Isolation Forest model
   - Listens to Redis for new transactions
   - Processes and logs to MongoDB
   - Exposes: Logs directory

---

## 🧪 Testing the Service

### Generate Test Transactions

```bash
# Generate 50 transactions, 10% fraud
python test_data_generator.py --count 50 --fraud-ratio 0.1

# Generate continuously (every 2 seconds)
python test_data_generator.py --continuous --interval 2.0
```

### Check MongoDB Data

```bash
# Connect to MongoDB
docker exec -it fraud_mongodb_wsl mongosh -u admin -p password

# Use fraud_detection database
use fraud_detection

# View fraud detections
db.fraud_detections.find().limit(5).pretty()

# Count fraud cases
db.fraud_detections.countDocuments({"prediction.is_fraud": true})

# View all transactions
db.transactions.find().limit(10).pretty()
```

### Monitor Service Logs

```bash
# View all logs
docker-compose logs -f

# View only ML service logs
docker-compose logs -f ml-service

# View last 100 lines
docker-compose logs --tail=100 ml-service
```

---

## 🔍 Troubleshooting

### Check if Services are Running

```bash
# View running containers
docker-compose ps

# Check Redis
docker exec fraud_redis_wsl redis-cli ping

# Check MongoDB
docker exec fraud_mongodb_wsl mongosh --eval "db.adminCommand('ping')"
```

### Restart Services

```bash
# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart ml-service
```

### View Container Logs

```bash
# ML Service logs
docker logs fraud_ml_service_wsl

# Redis logs
docker logs fraud_redis_wsl

# MongoDB logs
docker logs fraud_mongodb_wsl
```

### Clean Up and Start Fresh

```bash
# Stop and remove everything
docker-compose down -v

# Start again
docker-compose up -d
```

---

## 📊 Verify It's Working

### 1. Check Containers are Running:
```bash
docker-compose ps
```
All 3 services should show "Up"

### 2. Push a Transaction to Redis:
```bash
docker exec fraud_redis_wsl redis-cli
LPUSH transaction_queue '{"transaction_id":"test123","amount":100,"timestamp":"2024-01-15T10:00:00Z","merchant_id":"merchant_001","user_id":"user_001","location":{"lat":40.7128,"lng":-74.0060},"device_info":{"type":"mobile","browser":"chrome","os":"ios"},"payment_method":"credit_card","category":"shopping"}'
```

### 3. Check ML Service Logs:
```bash
docker logs fraud_ml_service_wsl --tail 20
```
Should show fraud detection processing

### 4. Check MongoDB:
```bash
docker exec fraud_mongodb_wsl mongosh -u admin -p password
```
```javascript
use fraud_detection
db.fraud_detections.countDocuments()
```
Should show at least 1 document

---

## 🎯 Current Project Status

✅ ML Service with Isolation Forest  
✅ Redis integration for transaction queue  
✅ MongoDB logging for fraud results  
✅ Docker setup for easy deployment  
✅ Test data generator  
✅ Complete documentation  

---

## 📝 Next Steps

1. **Run the service** using one of the options above
2. **Generate test data** to see fraud detection in action
3. **Check MongoDB** to view detection results
4. **Monitor logs** to see real-time processing
5. **Integrate** with your backend by pushing transactions to Redis

---

## 💡 Quick Commands Reference

| Task | Command |
|------|---------|
| Start all services | `docker-compose up -d` |
| Stop all services | `docker-compose down` |
| View logs | `docker-compose logs -f ml-service` |
| Generate test data | `python test_data_generator.py --count 20` |
| Check containers | `docker-compose ps` |
| Access MongoDB | `docker exec -it fraud_mongodb_wsl mongosh` |
| Access Redis | `docker exec -it fraud_redis_wsl redis-cli` |

---

**Need help?** Check the full documentation in `README.md` and `WSL-SETUP.md`
