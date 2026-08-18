import threading, time
from datetime import datetime

class RealScheduler:
    def __init__(self):
        self.tasks = {}
        self.running = True
        self.counter = 0
        threading.Thread(target=self._loop, daemon=True).start()
        print("Scheduler started")
    
    def _loop(self):
        while self.running:
            now = time.time()
            for task_id, task in list(self.tasks.items()):
                if task['next_run'] <= now and task['active']:
                    task['func']()
                    task['run_count'] += 1
                    task['active'] = False
            time.sleep(1)
    
    def schedule(self, func, delay):
        self.counter += 1
        task_id = f"task_{self.counter}"
        self.tasks[task_id] = {
            'func': func,
            'next_run': time.time() + delay,
            'run_count': 0,
            'active': True
        }
        return task_id
    
    def get_stats(self):
        return {
            'total': len(self.tasks),
            'completed': sum(1 for t in self.tasks.values() if not t['active'])
        }

if __name__ == "__main__":
    s = RealScheduler()
    
    def task1():
        print(f"  [Task 1] Ran at {datetime.now().strftime('%H:%M:%S')}")
    
    def task2():
        print(f"  [Task 2] Ran at {datetime.now().strftime('%H:%M:%S')}")
    
    s.schedule(task1, 2)
    s.schedule(task2, 4)
    print("2 tasks scheduled")
    
    time.sleep(6)
    print(f"Stats: {s.get_stats()}")
    s.running = False
