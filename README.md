# 🛡️ Quantum Key Distribution (BB84) Dashboard

A hybrid quantum-classical cryptographic simulation dashboard built with **Python**, **Qiskit**, and **Streamlit**. This application models the physical mechanics of the BB84 protocol, simulates real-time eavesdropping interceptions, calculates Quantum Bit Error Rates (QBER), and demonstrates safe symmetric AES-256 payload encryption with quantum-generated keys.

## 🚀 Features
* **Quantum Channel Simulation:** Models single-qubit state initialization across alternate bases (Z and X) and measurement mechanics.
* **Malicious Interception Modeling:** Simulate an active eavesdropper (Eve) with adjustable interception rates to observe quantum state collapse.
* **Automated Security Audit:** Aborts key generation if the Quantum Bit Error Rate (QBER) exceeds the absolute 11% safety threshold.
* **Hybrid Cryptography:** Hashes the finalized, uncompromised quantum secret bits into a cryptographically secure key for Fernet AES-256 encryption.

## 🔧 Installation & Setup

1. **Install dependencies:**
   
```bash
   pip install -r requirements.txt