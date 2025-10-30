import os
import json
import logging
import asyncio
import redis
import pymongo
from datetime import datetime
from typing import Dict, Any, Optional
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
from dataclasses import dataclass
import signal
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('fraud_detection.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class Transaction:
    """Transaction data structure"""
    transaction_id: str
    amount: float
    timestamp: str
    merchant_id: str
    user_id: str
    location: Dict[str, float]
    device_info: Dict[str, Any]
    payment_method: str
    category: str

class FraudDetectionService:
    """Main fraud detection service using Isolation Forest"""
    
    def __init__(self):
        self.redis_client = None
        self.mongo_client = None
        self.db = None
        self.model = None
        self.scaler = None
        self.is_running = True
        
        # Initialize connections
        self._setup_redis()
        self._setup_mongodb()
        self._load_or_train_model()
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _setup_redis(self):
        """Setup Redis connection"""
        try:
            redis_host = os.getenv('REDIS_HOST', 'localhost')
            redis_port = int(os.getenv('REDIS_PORT', 6379))
            redis_db = int(os.getenv('REDIS_DB', 0))
            
            self.redis_client = redis.Redis(
                host=redis_host,
                port=redis_port,
                db=redis_db,
                decode_responses=True
            )
            
            # Test connection
            self.redis_client.ping()
            logger.info("✅ Redis connection established")
            
        except Exception as e:
            logger.error(f"❌ Redis connection failed: {e}")
            raise
    
    def _setup_mongodb(self):
        """Setup MongoDB connection"""
        try:
            mongo_uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
            db_name = os.getenv('MONGO_DB_NAME', 'fraud_detection')
            
            self.mongo_client = pymongo.MongoClient(mongo_uri)
            self.db = self.mongo_client[db_name]
            
            # Test connection
            self.mongo_client.admin.command('ping')
            logger.info("✅ MongoDB connection established")
            
            # Create collections if they don't exist
            self.db.create_collection('fraud_detections')
            self.db.create_collection('transactions')
            
        except Exception as e:
            logger.error(f"❌ MongoDB connection failed: {e}")
            raise
    
    def _load_or_train_model(self):
        """Load existing model or train a new one"""
        model_path = 'models/isolation_forest_model.pkl'
        scaler_path = 'models/scaler.pkl'
        
        try:
            # Try to load existing model
            if os.path.exists(model_path) and os.path.exists(scaler_path):
                self.model = joblib.load(model_path)
                self.scaler = joblib.load(scaler_path)
                logger.info("✅ Loaded existing Isolation Forest model")
            else:
                logger.info("🔄 Training new Isolation Forest model...")
                self._train_model()
                
        except Exception as e:
            logger.warning(f"⚠️ Could not load existing model: {e}")
            logger.info("🔄 Training new model...")
            self._train_model()
    
    def _train_model(self):
        """Train Isolation Forest model with synthetic data"""
        # Create synthetic training data
        np.random.seed(42)
        n_samples = 10000
        
        # Normal transaction features
        normal_amounts = np.random.normal(100, 50, n_samples)
        normal_amounts = np.clip(normal_amounts, 1, 1000)  # Clip to realistic range
        
        normal_hours = np.random.randint(0, 24, n_samples)
        normal_days = np.random.randint(1, 31, n_samples)
        normal_merchants = np.random.randint(1, 100, n_samples)
        normal_users = np.random.randint(1, 1000, n_samples)
        
        # Combine features
        X = np.column_stack([
            normal_amounts,
            normal_hours,
            normal_days,
            normal_merchants,
            normal_users
        ])
        
        # Train Isolation Forest
        self.model = IsolationForest(
            contamination=0.1,  # Expect 10% anomalies
            random_state=42,
            n_estimators=100
        )
        
        # Scale features
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled)
        
        # Save model and scaler
        os.makedirs('models', exist_ok=True)
        joblib.dump(self.model, 'models/isolation_forest_model.pkl')
        joblib.dump(self.scaler, 'models/scaler.pkl')
        
        logger.info("✅ Isolation Forest model trained and saved")
    
    def _extract_features(self, transaction: Transaction) -> np.ndarray:
        """Extract features from transaction for model prediction"""
        # Parse timestamp
        timestamp = datetime.fromisoformat(transaction.timestamp.replace('Z', '+00:00'))
        
        features = np.array([
            transaction.amount,
            timestamp.hour,
            timestamp.day,
            hash(transaction.merchant_id) % 100,  # Merchant hash
            hash(transaction.user_id) % 1000,     # User hash
        ]).reshape(1, -1)
        
        return features
    
    def predict_fraud(self, transaction: Transaction) -> Dict[str, Any]:
        """Predict if transaction is fraudulent"""
        try:
            # Extract features
            features = self._extract_features(transaction)
            
            # Scale features
            features_scaled = self.scaler.transform(features)
            
            # Predict anomaly score and binary prediction
            anomaly_score = self.model.decision_function(features_scaled)[0]
            is_anomaly = self.model.predict(features_scaled)[0]
            
            # Convert to fraud probability (higher score = more normal)
            fraud_probability = max(0, min(1, (1 - anomaly_score) / 2))
            
            result = {
                'transaction_id': transaction.transaction_id,
                'is_fraud': is_anomaly == -1,
                'fraud_probability': fraud_probability,
                'anomaly_score': anomaly_score,
                'timestamp': datetime.utcnow().isoformat(),
                'model_version': 'isolation_forest_v1'
            }
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Error in fraud prediction: {e}")
            return {
                'transaction_id': transaction.transaction_id,
                'is_fraud': False,
                'fraud_probability': 0.0,
                'anomaly_score': 0.0,
                'timestamp': datetime.utcnow().isoformat(),
                'error': str(e)
            }
    
    def _log_to_mongodb(self, transaction: Transaction, prediction: Dict[str, Any]):
        """Log transaction and prediction to MongoDB"""
        try:
            # Prepare document
            document = {
                'transaction': {
                    'transaction_id': transaction.transaction_id,
                    'amount': transaction.amount,
                    'timestamp': transaction.timestamp,
                    'merchant_id': transaction.merchant_id,
                    'user_id': transaction.user_id,
                    'location': transaction.location,
                    'device_info': transaction.device_info,
                    'payment_method': transaction.payment_method,
                    'category': transaction.category
                },
                'prediction': prediction,
                'created_at': datetime.utcnow()
            }
            
            # Insert into fraud_detections collection
            self.db.fraud_detections.insert_one(document)
            
            # Also insert transaction separately for analytics
            self.db.transactions.insert_one(document['transaction'])
            
            logger.info(f"📝 Logged transaction {transaction.transaction_id} to MongoDB")
            
        except Exception as e:
            logger.error(f"❌ Error logging to MongoDB: {e}")
    
    async def _process_transaction(self, transaction_data: str):
        """Process a single transaction from Redis"""
        try:
            # Parse transaction data
            data = json.loads(transaction_data)
            
            # Create Transaction object
            transaction = Transaction(
                transaction_id=data['transaction_id'],
                amount=float(data['amount']),
                timestamp=data['timestamp'],
                merchant_id=data['merchant_id'],
                user_id=data['user_id'],
                location=data.get('location', {'lat': 0, 'lng': 0}),
                device_info=data.get('device_info', {}),
                payment_method=data.get('payment_method', 'unknown'),
                category=data.get('category', 'unknown')
            )
            
            # Predict fraud
            prediction = self.predict_fraud(transaction)
            
            # Log to MongoDB
            self._log_to_mongodb(transaction, prediction)
            
            # Log result
            if prediction['is_fraud']:
                logger.warning(f"🚨 FRAUD DETECTED: Transaction {transaction.transaction_id} "
                             f"(Probability: {prediction['fraud_probability']:.3f})")
            else:
                logger.info(f"✅ Normal transaction: {transaction.transaction_id} "
                          f"(Probability: {prediction['fraud_probability']:.3f})")
                
        except Exception as e:
            logger.error(f"❌ Error processing transaction: {e}")
    
    async def listen_to_redis(self):
        """Continuously listen to Redis for new transactions"""
        logger.info("🎧 Starting Redis listener...")
        
        try:
            while self.is_running:
                try:
                    # Blocking pop from Redis list
                    result = self.redis_client.blpop('transaction_queue', timeout=1)
                    
                    if result:
                        _, transaction_data = result
                        await self._process_transaction(transaction_data)
                    else:
                        # No data available, continue
                        await asyncio.sleep(0.1)
                        
                except redis.RedisError as e:
                    logger.error(f"❌ Redis error: {e}")
                    await asyncio.sleep(1)
                    
        except Exception as e:
            logger.error(f"❌ Error in Redis listener: {e}")
        finally:
            logger.info("🛑 Redis listener stopped")
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"🛑 Received signal {signum}, shutting down gracefully...")
        self.is_running = False
    
    async def start(self):
        """Start the fraud detection service"""
        logger.info("🚀 Starting Fraud Detection Service...")
        
        try:
            # Start Redis listener
            await self.listen_to_redis()
            
        except KeyboardInterrupt:
            logger.info("🛑 Service interrupted by user")
        except Exception as e:
            logger.error(f"❌ Service error: {e}")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Cleanup resources"""
        logger.info("🧹 Cleaning up resources...")
        
        if self.redis_client:
            self.redis_client.close()
            
        if self.mongo_client:
            self.mongo_client.close()
            
        logger.info("✅ Cleanup completed")

async def main():
    """Main entry point"""
    service = FraudDetectionService()
    await service.start()

if __name__ == "__main__":
    asyncio.run(main())
