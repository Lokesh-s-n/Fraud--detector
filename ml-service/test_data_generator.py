#!/usr/bin/env python3
"""
Test data generator for the fraud detection service.
This script generates sample transaction data and pushes it to Redis for testing.
"""

import json
import random
import time
import redis
from datetime import datetime, timedelta
from typing import Dict, Any
import argparse

class TransactionGenerator:
    """Generate realistic transaction data for testing"""
    
    def __init__(self, redis_host='localhost', redis_port=6379, redis_db=0):
        self.redis_client = redis.Redis(
            host=redis_host,
            port=redis_port,
            db=redis_db,
            decode_responses=True
        )
        
        # Sample data for realistic transactions
        self.merchants = [
            'amazon', 'walmart', 'target', 'starbucks', 'mcdonalds',
            'netflix', 'spotify', 'uber', 'lyft', 'gas_station',
            'grocery_store', 'pharmacy', 'restaurant', 'hotel', 'airline'
        ]
        
        self.payment_methods = ['credit_card', 'debit_card', 'paypal', 'apple_pay', 'google_pay']
        self.categories = ['shopping', 'food', 'transportation', 'entertainment', 'utilities', 'healthcare']
        
        self.device_types = ['mobile', 'desktop', 'tablet']
        self.browsers = ['chrome', 'firefox', 'safari', 'edge']
        
        # User and merchant IDs
        self.user_ids = [f"user_{i:04d}" for i in range(1, 1001)]
        self.merchant_ids = [f"merchant_{i:04d}" for i in range(1, 101)]
    
    def generate_normal_transaction(self) -> Dict[str, Any]:
        """Generate a normal transaction"""
        return {
            'transaction_id': f"txn_{int(time.time() * 1000)}_{random.randint(1000, 9999)}",
            'amount': round(random.uniform(10, 500), 2),
            'timestamp': (datetime.utcnow() - timedelta(minutes=random.randint(0, 60))).isoformat() + 'Z',
            'merchant_id': random.choice(self.merchant_ids),
            'user_id': random.choice(self.user_ids),
            'location': {
                'lat': round(random.uniform(25.0, 49.0), 6),
                'lng': round(random.uniform(-125.0, -66.0), 6)
            },
            'device_info': {
                'type': random.choice(self.device_types),
                'browser': random.choice(self.browsers),
                'os': random.choice(['windows', 'macos', 'ios', 'android'])
            },
            'payment_method': random.choice(self.payment_methods),
            'category': random.choice(self.categories)
        }
    
    def generate_fraudulent_transaction(self) -> Dict[str, Any]:
        """Generate a fraudulent transaction with suspicious patterns"""
        # Fraudulent transactions often have:
        # - Unusually high amounts
        # - Odd hours
        # - Suspicious locations
        # - New devices
        
        base_transaction = self.generate_normal_transaction()
        
        # Make it suspicious
        base_transaction['amount'] = round(random.uniform(1000, 10000), 2)  # High amount
        base_transaction['timestamp'] = (datetime.utcnow() - timedelta(hours=random.randint(0, 2))).isoformat() + 'Z'
        
        # Suspicious location (far from typical locations)
        base_transaction['location'] = {
            'lat': round(random.uniform(-50.0, 50.0), 6),
            'lng': round(random.uniform(-180.0, 180.0), 6)
        }
        
        # New device
        base_transaction['device_info'] = {
            'type': 'mobile',
            'browser': 'unknown',
            'os': 'unknown'
        }
        
        return base_transaction
    
    def push_transaction(self, transaction: Dict[str, Any]):
        """Push transaction to Redis queue"""
        try:
            self.redis_client.lpush('transaction_queue', json.dumps(transaction))
            print(f"✅ Pushed transaction: {transaction['transaction_id']}")
        except Exception as e:
            print(f"❌ Error pushing transaction: {e}")
    
    def generate_batch(self, count: int, fraud_ratio: float = 0.1):
        """Generate a batch of transactions with specified fraud ratio"""
        fraud_count = int(count * fraud_ratio)
        normal_count = count - fraud_count
        
        print(f"🔄 Generating {count} transactions ({fraud_count} fraudulent, {normal_count} normal)")
        
        # Generate fraudulent transactions
        for _ in range(fraud_count):
            transaction = self.generate_fraudulent_transaction()
            self.push_transaction(transaction)
            time.sleep(0.1)  # Small delay
        
        # Generate normal transactions
        for _ in range(normal_count):
            transaction = self.generate_normal_transaction()
            self.push_transaction(transaction)
            time.sleep(0.1)  # Small delay
        
        print(f"✅ Generated {count} transactions")

def main():
    parser = argparse.ArgumentParser(description='Generate test transaction data')
    parser.add_argument('--count', type=int, default=10, help='Number of transactions to generate')
    parser.add_argument('--fraud-ratio', type=float, default=0.1, help='Ratio of fraudulent transactions (0.0-1.0)')
    parser.add_argument('--redis-host', default='localhost', help='Redis host')
    parser.add_argument('--redis-port', type=int, default=6379, help='Redis port')
    parser.add_argument('--continuous', action='store_true', help='Generate transactions continuously')
    parser.add_argument('--interval', type=float, default=1.0, help='Interval between transactions in continuous mode (seconds)')
    
    args = parser.parse_args()
    
    generator = TransactionGenerator(
        redis_host=args.redis_host,
        redis_port=args.redis_port
    )
    
    try:
        if args.continuous:
            print(f"🔄 Starting continuous transaction generation (interval: {args.interval}s)")
            while True:
                # Randomly decide if this should be fraudulent
                is_fraud = random.random() < args.fraud_ratio
                
                if is_fraud:
                    transaction = generator.generate_fraudulent_transaction()
                else:
                    transaction = generator.generate_normal_transaction()
                
                generator.push_transaction(transaction)
                time.sleep(args.interval)
        else:
            generator.generate_batch(args.count, args.fraud_ratio)
            
    except KeyboardInterrupt:
        print("\n🛑 Transaction generation stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
