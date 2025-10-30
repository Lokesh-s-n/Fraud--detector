# Fraud Detection ML Microservice

A Python microservice that uses an Isolation Forest machine learning model to detect fraudulent transactions in real-time. The service continuously listens to Redis for new transactions, processes them through the ML model, and logs results to MongoDB.

## Features

- **Isolation Forest Model**: Uses scikit-learn's Isolation Forest for anomaly detection
- **Real-time Processing**: Continuously listens to Redis for new transactions
- **MongoDB Logging**: Stores all transactions and fraud detection results
- **Docker Support**: Complete containerization with Docker Compose
- **Test Data Generator**: Tool to generate realistic test transactions
- **Graceful Shutdown**: Proper signal handling for clean service termination

## Architecture

```
Redis Queue → ML Service → MongoDB
     ↓            ↓           ↓
Transactions → Fraud Detection → Logging
```

## Quick Start

### Using Docker Compose (Recommended)

1. **Clone and navigate to the service directory:**
   ```bash
   cd fraud-detector/ml-service
   ```

2. **Start all services:**
   ```bash
   docker-compose up -d
   ```

3. **Generate test data:**
   ```bash
   # Generate 50 transactions with 20% fraud ratio
   python test_data_generator.py --count 50 --fraud-ratio 0.2
   ```

4. **View logs:**
   ```bash
   docker-compose logs -f ml-service
   ```

### Manual Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start Redis and MongoDB:**
   ```bash
   # Redis
   redis-server
   
   # MongoDB
   mongod
   ```

3. **Run the service:**
   ```bash
   python app.py
   ```

4. **Generate test data:**
   ```bash
   python test_data_generator.py --count 10
   ```

## Configuration

The service can be configured using environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `REDIS_HOST` | localhost | Redis server host |
| `REDIS_PORT` | 6379 | Redis server port |
| `REDIS_DB` | 0 | Redis database number |
| `MONGO_URI` | mongodb://localhost:27017/ | MongoDB connection string |
| `MONGO_DB_NAME` | fraud_detection | MongoDB database name |
| `LOG_LEVEL` | INFO | Logging level |

## API Usage

### Transaction Format

Transactions should be pushed to the `transaction_queue` Redis list in the following JSON format:

```json
{
  "transaction_id": "txn_1234567890_1234",
  "amount": 150.75,
  "timestamp": "2024-01-15T10:30:00Z",
  "merchant_id": "merchant_0001",
  "user_id": "user_0001",
  "location": {
    "lat": 40.7128,
    "lng": -74.0060
  },
  "device_info": {
    "type": "mobile",
    "browser": "chrome",
    "os": "ios"
  },
  "payment_method": "credit_card",
  "category": "shopping"
}
```

### Pushing Transactions to Redis

```python
import redis
import json

# Connect to Redis
r = redis.Redis(host='localhost', port=6379, db=0)

# Transaction data
transaction = {
    "transaction_id": "txn_1234567890_1234",
    "amount": 150.75,
    "timestamp": "2024-01-15T10:30:00Z",
    "merchant_id": "merchant_0001",
    "user_id": "user_0001",
    "location": {"lat": 40.7128, "lng": -74.0060},
    "device_info": {"type": "mobile", "browser": "chrome", "os": "ios"},
    "payment_method": "credit_card",
    "category": "shopping"
}

# Push to queue
r.lpush('transaction_queue', json.dumps(transaction))
```

## MongoDB Collections

The service creates two collections in MongoDB:

### `fraud_detections`
Contains complete transaction data with fraud detection results:
```json
{
  "_id": ObjectId("..."),
  "transaction": { /* transaction data */ },
  "prediction": {
    "transaction_id": "txn_1234567890_1234",
    "is_fraud": false,
    "fraud_probability": 0.15,
    "anomaly_score": 0.1,
    "timestamp": "2024-01-15T10:30:01Z",
    "model_version": "isolation_forest_v1"
  },
  "created_at": ISODate("2024-01-15T10:30:01Z")
}
```

### `transactions`
Contains only transaction data for analytics:
```json
{
  "_id": ObjectId("..."),
  "transaction_id": "txn_1234567890_1234",
  "amount": 150.75,
  "timestamp": "2024-01-15T10:30:00Z",
  "merchant_id": "merchant_0001",
  "user_id": "user_0001",
  "location": {"lat": 40.7128, "lng": -74.0060},
  "device_info": {"type": "mobile", "browser": "chrome", "os": "ios"},
  "payment_method": "credit_card",
  "category": "shopping"
}
```

## Test Data Generator

The `test_data_generator.py` script helps you generate realistic test data:

```bash
# Generate 100 transactions with 15% fraud ratio
python test_data_generator.py --count 100 --fraud-ratio 0.15

# Generate transactions continuously
python test_data_generator.py --continuous --interval 2.0

# Use custom Redis connection
python test_data_generator.py --redis-host localhost --redis-port 6379
```

### Generator Options

- `--count`: Number of transactions to generate
- `--fraud-ratio`: Ratio of fraudulent transactions (0.0-1.0)
- `--continuous`: Generate transactions continuously
- `--interval`: Interval between transactions in continuous mode (seconds)
- `--redis-host`: Redis host (default: localhost)
- `--redis-port`: Redis port (default: 6379)

## Model Details

### Isolation Forest Algorithm

The service uses scikit-learn's Isolation Forest, which is particularly effective for fraud detection because:

- **Unsupervised Learning**: No need for labeled fraud data
- **Anomaly Detection**: Identifies outliers in transaction patterns
- **Feature Engineering**: Extracts meaningful features from transaction data

### Features Used

1. **Amount**: Transaction amount
2. **Hour**: Hour of day (0-23)
3. **Day**: Day of month (1-31)
4. **Merchant Hash**: Hashed merchant ID (0-99)
5. **User Hash**: Hashed user ID (0-999)

### Model Training

The model is automatically trained on startup using synthetic data if no existing model is found. The model is saved to `models/isolation_forest_model.pkl` and the scaler to `models/scaler.pkl`.

## Monitoring and Logging

### Log Files

- `fraud_detection.log`: Application logs
- Console output: Real-time service status

### Log Levels

- **INFO**: Normal operations, transaction processing
- **WARNING**: Fraud detected
- **ERROR**: Connection issues, processing errors

### Health Checks

The Docker container includes health checks for:
- Redis connectivity
- MongoDB connectivity
- Service responsiveness

## Development

### Project Structure

```
ml-service/
├── app.py                    # Main application
├── config.py                 # Configuration management
├── test_data_generator.py    # Test data generator
├── requirements.txt          # Python dependencies
├── Dockerfile               # Container definition
├── docker-compose.yml       # Multi-service setup
├── README.md               # This file
├── models/                 # ML model storage
└── logs/                   # Log files
```

### Adding New Features

1. **New ML Models**: Extend the `FraudDetectionService` class
2. **Additional Features**: Modify the `_extract_features` method
3. **New Data Sources**: Add new Redis listeners or API endpoints
4. **Enhanced Logging**: Extend the `_log_to_mongodb` method

## Troubleshooting

### Common Issues

1. **Redis Connection Failed**
   - Check if Redis is running: `redis-cli ping`
   - Verify connection settings in environment variables

2. **MongoDB Connection Failed**
   - Check if MongoDB is running: `mongosh --eval "db.adminCommand('ping')"`
   - Verify connection string and credentials

3. **Model Training Issues**
   - Ensure `models/` directory exists and is writable
   - Check Python dependencies are installed correctly

4. **No Transactions Processed**
   - Verify transactions are being pushed to `transaction_queue`
   - Check Redis list: `redis-cli llen transaction_queue`

### Debug Mode

Set `LOG_LEVEL=DEBUG` for detailed logging:

```bash
export LOG_LEVEL=DEBUG
python app.py
```

## Performance Considerations

- **Batch Processing**: Consider processing multiple transactions in batches for better throughput
- **Model Updates**: Retrain model periodically with new data
- **Resource Monitoring**: Monitor CPU and memory usage for large transaction volumes
- **Redis Memory**: Monitor Redis memory usage for queue size

## Security Notes

- Use authentication for Redis and MongoDB in production
- Encrypt sensitive transaction data
- Implement proper access controls
- Regular security updates for dependencies

## License

This project is part of the fraud detection system and follows the same licensing terms.
