import threading, time
from collections import defaultdict

class RealEventBus:
    def __init__(self):
        self.handlers = defaultdict(list)
        self.event_count = 0
        self.lock = threading.Lock()
    
    def subscribe(self, event_type, handler):
        with self.lock:
            self.handlers[event_type].append(handler)
        return True
    
    def publish(self, event_type, data=None):
        with self.lock:
            self.event_count += 1
            handlers = self.handlers.get(event_type, [])
        for handler in handlers:
            handler(data)
        return len(handlers)
    
    def get_stats(self):
        return {
            'total_events': self.event_count,
            'event_types': len(self.handlers),
            'total_handlers': sum(len(h) for h in self.handlers.values())
        }

if __name__ == "__main__":
    bus = RealEventBus()
    
    print("=" * 50)
    print("REAL EVENT BUS TEST")
    print("=" * 50)
    
    def on_user_registered(data):
        print(f"  Handler 1: User registered - {data}")
    
    def on_payment(data):
        print(f"  Handler 2: Payment - {data}")
    
    bus.subscribe("user_registered", on_user_registered)
    bus.subscribe("payment", on_payment)
    print("2 handlers subscribed")
    
    bus.publish("user_registered", "alice@test.com")
    bus.publish("payment", {"amount": 100})
    
    print(f"Stats: {bus.get_stats()}")
    print("=" * 50)
