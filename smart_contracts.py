#!/usr/bin/env python3
"""Smart Contracts System"""
import json, time, hashlib, sqlite3

class SmartContracts:
    def __init__(self):
        self.db = sqlite3.connect("contracts.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS contracts(
            id TEXT PRIMARY KEY, name TEXT, code TEXT, creator TEXT,
            state TEXT, created_at REAL, executed_at REAL)""")
        self.db.commit()
    
    def deploy(self, name, code, creator):
        contract_id = hashlib.sha256(f"{name}{code}{time.time()}".encode()).hexdigest()[:20]
        self.db.execute("INSERT INTO contracts VALUES(?,?,?,?,?,?,?)",
                       (contract_id, name, code, creator, "{}", time.time(), None))
        self.db.commit()
        return contract_id
    
    def execute(self, contract_id, action, params):
        contract = self.db.execute("SELECT * FROM contracts WHERE id=?",
                                   (contract_id,)).fetchone()
        if contract:
            state = json.loads(contract[4])
            state['last_action'] = action
            state['last_params'] = params
            state['execution_count'] = state.get('execution_count', 0) + 1
            self.db.execute("UPDATE contracts SET state=?, executed_at=? WHERE id=?",
                          (json.dumps(state), time.time(), contract_id))
            self.db.commit()
            return state
        return None
    
    def get_status(self):
        return {
            'contracts': self.db.execute("SELECT COUNT(*) FROM contracts").fetchone()[0],
            'executed': self.db.execute("SELECT COUNT(*) FROM contracts WHERE executed_at IS NOT NULL").fetchone()[0]
        }
