import os
from typing import Optional

class Config:
    """Configuration class for the fraud detection service"""
    
    # Redis Configuration
    REDIS_HOST: str = os.getenv('REDIS_HOST', 'localhost')
    REDIS_PORT: int = int(os.getenv('REDIS_PORT', 6379))
    REDIS_DB: int = int(os.getenv('REDIS_DB', 0))
    
    # MongoDB Configuration
    MONGO_URI: str = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
    MONGO_DB_NAME: str = os.getenv('MONGO_DB_NAME', 'fraud_detection')
    
    # Service Configuration
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    MODEL_RETRAIN_INTERVAL: int = int(os.getenv('MODEL_RETRAIN_INTERVAL', 86400))  # 24 hours
    
    # Model Configuration
    MODEL_PATH: str = 'models/isolation_forest_model.pkl'
    SCALER_PATH: str = 'models/scaler.pkl'
    
    # Redis Queue Names
    TRANSACTION_QUEUE: str = 'transaction_queue'
    
    @classmethod
    def validate(cls) -> bool:
        """Validate configuration"""
        required_vars = [
            'REDIS_HOST',
            'MONGO_URI'
        ]
        
        for var in required_vars:
            if not getattr(cls, var):
                raise ValueError(f"Required configuration variable {var} is not set")
        
        return True
