import random
import hashlib
import base64
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from cryptography.fernet import Fernet
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import track
from rich.text import Text

console = Console()

class QuantumEntity:
    def __init__(self, num_qubits: int):
        self.num_qubits = num_qubits
        self.bases = np.random.choice(['Z', 'X'], size=num_qubits)

class Alice(QuantumEntity):
    def __init__(self, num_qubits: int):
        super().__init__(num_qubits)
        self.bits = np.random.randint(2, size=num_qubits)

    def encode_qubit(self, index: int, qc: QuantumCircuit):
        if self.bits[index] == 1: qc.x(0)
        if self.bases[index] == 'X': qc.h(0)

class Bob(QuantumEntity):
    def __init__(self, num_qubits: int):
        super().__init__(num_qubits)
        self.measured_bits = []

    def measure_qubit(self, index: int, qc: QuantumCircuit, simulator: AerSimulator):
        if self.bases[index] == 'X': qc.h(0)
        qc.measure(0, 0)
        result = simulator.run(qc, shots=1).result()
        self.measured_bits.append(int(list(result.get_counts().keys())[0]))

class Eve(QuantumEntity):
    def __init__(self, interception_rate: float):
        self.interception_rate = interception_rate

    def intercept(self, qc: QuantumCircuit) -> bool:
        if random.random() < self.interception_rate:
            if random.choice(['Z', 'X']) == 'X': qc.h(0)
            qc.measure(0, 0)
            return True
        return False

class Protocol:
    def __init__(self):
        self.simulator = AerSimulator()

    def transmit(self, alice: Alice, bob: Bob, eve: Eve = None):
        interceptions = 0
        for i in track(range(alice.num_qubits), description="[cyan]Transmitting Qubits..."):
            qc = QuantumCircuit(1, 1)
            alice.encode_qubit(i, qc)
            if eve and eve.intercept(qc): interceptions += 1
            bob.measure_qubit(i, qc, self.simulator)
            
        if eve:
            console.print(f"[bold yellow][!] Eve intercepted {interceptions}/{alice.num_qubits} qubits.[/bold yellow]")

    def audit_and_encrypt(self, alice: Alice, bob: Bob, message: str):
        matching = (alice.bases == bob.bases)
        sifted_alice = alice.bits[matching]
        sifted_bob = np.array(bob.measured_bits)[matching]
        
        key_len = len(sifted_alice)
        check_size = int(key_len * 0.5)
        
        check_idx = np.random.choice(key_len, size=check_size, replace=False)
        errors = np.sum(sifted_alice[check_idx] != sifted_bob[check_idx])
        qber = errors / check_size if check_size > 0 else 0
        
        table = Table(title="Quantum Security Audit", show_header=True, header_style="bold magenta")
        table.add_column("Metric"); table.add_column("Value")
        table.add_row("Total Sifted Bits", str(key_len))
        table.add_row("Quantum Bit Error Rate (QBER)", f"{qber * 100:.2f}%")
        console.print(table)

        if qber > 0.11:
            console.print(Panel(Text("🚨 CRITICAL ALERT: Man-in-the-Middle attack confirmed. ABORTING.", style="bold red")))
            return

        console.print("[bold green]✅ Channel secure. Target lock achieved.[/bold green]")
        safe_idx = np.setdiff1d(np.arange(key_len), check_idx)
        quantum_key = sifted_alice[safe_idx]

        aes_key = hashlib.sha256("".join(map(str, quantum_key)).encode()).digest()
        cipher = Fernet(base64.urlsafe_b64encode(aes_key))
        encrypted = cipher.encrypt(message.encode())
        
        console.print(f"\n[bold cyan]--- Hybrid AES Transmission ---[/bold cyan]")
        console.print(f"[dim]Plaintext:[/dim] {message}")
        console.print(f"[bold green]Decrypted:[/bold green] {cipher.decrypt(encrypted).decode()}")

if __name__ == "__main__":
    console.clear()
    console.print(Panel.fit("Quantum Key Distribution Framework", style="bold blue"))
    protocol = Protocol()

    console.print("\n[bold white]>>> SCENARIO 1: SECURE CHANNEL (NO HACKER)[/bold white]")
    a1, b1 = Alice(200), Bob(200)
    protocol.transmit(a1, b1)
    protocol.audit_and_encrypt(a1, b1, "Operation is a go.")

    console.print("\n[bold white]>>> SCENARIO 2: HOSTILE ENVIRONMENT (HACKER ACTIVE)[/bold white]")
    a2, b2, eve = Alice(200), Bob(200), Eve(0.4)
    protocol.transmit(a2, b2, eve)
    protocol.audit_and_encrypt(a2, b2, "You should not see this message.")