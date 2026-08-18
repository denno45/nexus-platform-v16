#!/usr/bin/env python3
"""REAL Job Queue with worker threads"""
import threading, queue, time, random, hashlib

class RealJobQueue:
    def __init__(self, num_workers=3):
        self.job_queue = queue.Queue()
        self.results = {}
        self.workers = []
        self.running = True
        
        # Start workers
        for i in range(num_workers):
            worker = threading.Thread(target=self._worker_loop, args=(i,), daemon=True)
            worker.start()
            self.workers.append(worker)
        
        print(f"✅ {num_workers} workers started")
    
    def _worker_loop(self, worker_id):
        """Real worker processing"""
        while self.running:
            try:
                job_id, job_func, args = self.job_queue.get(timeout=1)
                
                # Process job
                start = time.time()
                result = job_func(*args)
                processing_time = time.time() - start
                
                self.results[job_id] = {
                    'result': result,
                    'worker': worker_id,
                    'time': round(processing_time, 3)
                }
                
                self.job_queue.task_done()
            except queue.Empty:
                continue
    
    def submit_job(self, job_id, job_func, *args):
        """Submit job to queue"""
        self.job_queue.put((job_id, job_func, args))
        return job_id
    
    def get_result(self, job_id):
        """Get job result"""
        return self.results.get(job_id)
    
    def get_pending_count(self):
        return self.job_queue.qsize()

if __name__ == "__main__":
    q = RealJobQueue(num_workers=2)
    
    print("\n📋 Submitting jobs...")
    
    # Submit real jobs
    q.submit_job("job1", lambda x: x * 2, 5)
    q.submit_job("job2", lambda x: x ** 2, 4)
    q.submit_job("job3", lambda x: sum(range(x)), 100)
    q.submit_job("job4", lambda x: hashlib.sha256(str(x).encode()).hexdigest()[:10], 42)
    
    print(f"✅ 4 jobs submitted")
    print(f"Pending: {q.get_pending_count()}")
    
    # Wait for processing
    time.sleep(3)
    
    print("\n📊 Results:")
    for job_id in ["job1", "job2", "job3", "job4"]:
        result = q.get_result(job_id)
        if result:
            print(f"  {job_id}: {result['result']} (worker {result['worker']}, {result['time']}s)")
    
    q.running = False
