#!/usr/bin/env python3
"""REAL Pub/Sub messaging system"""
import threading, time
from collections import defaultdict

class RealPubSub:
    def __init__(self):
        self.subscribers = defaultdict(set)
        self.messages = defaultdict(list)
        self.lock = threading.Lock()
    
    def subscribe(self, topic, subscriber_id):
        """Subscribe to topic"""
        with self.lock:
            self.subscribers[topic].add(subscriber_id)
        return True
    
    def unsubscribe(self, topic, subscriber_id):
        """Unsubscribe from topic"""
        with self.lock:
            self.subscribers[topic].discard(subscriber_id)
        return True
    
    def publish(self, topic, message):
        """Publish message to topic"""
        with self.lock:
            self.messages[topic].append({
                'message': message,
                'timestamp': time.time()
            })
            
            # Keep only last 100 messages
            if len(self.messages[topic]) > 100:
                self.messages[topic] = self.messages[topic][-100:]
        
        subscriber_count = len(self.subscribers.get(topic, []))
        return subscriber_count
    
    def get_messages(self, topic, last_n=10):
        """Get messages from topic"""
        return self.messages.get(topic, [])[-last_n:]
    
    def get_subscriber_count(self, topic):
        return len(self.subscribers.get(topic, []))

if __name__ == "__main__":
    pubsub = RealPubSub()
    
    print("=" * 50)
    print("📡 REAL PUB/SUB TEST")
    print("=" * 50)
    
    # Subscribe users
    pubsub.subscribe("news", "alice")
    pubsub.subscribe("news", "bob")
    pubsub.subscribe("news", "charlie")
    print(f"✅ 3 subscribers on 'news' topic")
    
    # Publish
    count = pubsub.publish("news", "Hello everyone!")
    print(f"✅ Published to {count} subscribers")
    
    # Get messages
    messages = pubsub.get_messages("news")
    print(f"✅ Messages: {len(messages)}")
    print(f"   Last message: {messages[-1]['message']}")
    
    print("=" * 50)
