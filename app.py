import streamlit as st
import pandas as pd
import numpy as np
import random
import hashlib
import base64
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from cryptography.fernet import Fernet

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="QKD Simulator", page_icon="🛡️", layout="wide")
st.title("🛡️ Quantum Key Distribution (BB84) Dashboard")
st.markdown("A hybrid quantum-classical cryptographic framework. Generate a secure key via quantum simulation, audit for eavesdroppers, and encrypt payloads using AES-256.")

# --- SIDEBAR CONTROLS ---
st.sidebar.header("Simulation Parameters")
num_qubits = st.sidebar.slider("Number of Qubits to Transmit", min_value=50, max_value=500, value=200, step=50)
eve_presence = st.sidebar.slider("Eve's Interception Rate (Hacker)", min_value=0.0, max_value=1.0, value=0.0, step=0.1)

# --- CORE QUANTUM LOGIC ---
@st.cache_data(show_spinner=False)
def run_quantum_simulation(qubits, interception_rate):
    simulator = AerSimulator()
    a_bits = np.random.randint(2, size=qubits)
    a_bases = np.random.choice(['Z', 'X'], size=qubits)
    b_bases = np.random.choice(['Z', 'X'], size=qubits)
    b_results = []
    
    interceptions = 0
    for i in range(qubits):
        qc = QuantumCircuit(1, 1)
        
        # 1. Alice prepares the qubit state
        if a_bits[i] == 1: 
            qc.x(0)
        if a_bases[i] == 'X': 
            qc.h(0)
            
        # 2. Eve intercepts (attacks the channel)
        if random.random() < interception_rate:
            interceptions += 1
            eve_basis = random.choice(['Z', 'X'])
            if eve_basis == 'X': 
                qc.h(0)
            qc.measure(0, 0)
            # If measured in X basis, we must rotate back before sending to Bob
            if eve_basis == 'X': 
                qc.h(0)
                
        # 3. Bob measures the incoming qubit
        if b_bases[i] == 'X': 
            qc.h(0)
        qc.measure(0, 0)
        
        # 4. Run execution safely
        job = simulator.run(qc, shots=1)
        result = job.result()
        counts = result.get_counts()
        
        # Safe extraction of the binary string result ('0' or '1')
        measured_bit = int(list(counts.keys())[0])
        b_results.append(measured_bit)
        
    return a_bits, a_bases, b_bases, np.array(b_results), interceptions

# --- EXECUTION ---
if st.sidebar.button("Launch Quantum Transmission", type="primary"):
    with st.spinner('Transmitting qubits over quantum channel...'):
        a_bits, a_bases, b_bases, b_results, interceptions = run_quantum_simulation(num_qubits, eve_presence)
        
        # Sifting phase
        match_idx = (a_bases == b_bases)
        sifted_a = a_bits[match_idx]
        sifted_b = b_results[match_idx]
        
        # Audit phase (Sacrifice 50% for security check)
        key_len = len(sifted_a)
        check_size = int(key_len * 0.5)
        
        if check_size > 0:
            check_idx = np.random.choice(key_len, size=check_size, replace=False)
            errors = np.sum(sifted_a[check_idx] != sifted_b[check_idx])
            qber = errors / check_size
        else:
            check_idx = np.array([], dtype=int)
            qber = 0

        # --- UI: METRICS ROW ---
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Qubits Transmitted", num_qubits)
        col2.metric("Sifted Key Length", key_len)
        col3.metric("Eve Interceptions", interceptions)
        
        # Quantify QBER against the 11% Shor-Preskill threshold
        delta_val = (qber - 0.11) * 100
        col4.metric(
            label="QBER (Error Rate)", 
            value=f"{qber*100:.2f}%", 
            delta=f"{delta_val:+.2f}% vs Threshold", 
            delta_color="inverse"
        )

        st.divider()

        # --- UI: SECURITY AUDIT ---
        st.subheader("Security Audit & Key Generation")
        if qber > 0.11:
            st.error(f"🚨 CRITICAL ALERT: Quantum Bit Error Rate ({qber*100:.2f}%) exceeds the 11% safe threshold. Eavesdropper detected. Key generation aborted.")
        else:
            st.success("✅ Channel verified secure. No eavesdropper detected. Final key generated.")
            
            # Show Data Table of the matching bits
            if key_len > 0:
                st.write("Preview of Sifted Bases (Up to first 10 matches):")
                df = pd.DataFrame({
                    "Alice Base": a_bases[match_idx][:10],
                    "Bob Base": b_bases[match_idx][:10],
                    "Bit Value": sifted_a[:10]
                })
                st.dataframe(df, use_container_width=True)

                # --- UI: AES HYBRID ENCRYPTION ---
                st.divider()
                st.subheader("Hybrid AES Encryption Test")
                
                # Use remaining keys that weren't exposed in the audit
                safe_idx = np.setdiff1d(np.arange(key_len), check_idx)
                quantum_key = sifted_a[safe_idx]
                
                if len(quantum_key) > 0:
                    # Hash the bits to make a clean 256-bit AES symmetric key
                    key_string = "".join(map(str, quantum_key)).encode()
                    aes_key = hashlib.sha256(key_string).digest()
                    cipher = Fernet(base64.urlsafe_b64encode(aes_key))
                    
                    msg = st.text_input("Enter a secret message to encrypt:", "The Fort has been captured.")
                    if msg:
                        encrypted = cipher.encrypt(msg.encode())
                        st.info(f"**Locked Ciphertext (Sent over unsecured internet):** \n\n {encrypted.decode()}")
                        st.success(f"**Unlocked Plaintext (Bob decrypts with Quantum Key):** \n\n {cipher.decrypt(encrypted).decode()}")
                else:
                    st.warning("Not enough key bits left after security check to generate a cipher key. Try increasing the initial qubit count.")
            else:
                st.warning("No bases matched in this run. Try increasing the number of transmitted qubits.")