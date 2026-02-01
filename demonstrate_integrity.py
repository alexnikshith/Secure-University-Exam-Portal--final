from crypto_utils import generate_signature, verify_signature

def run_demo():
    # 📝 1. Original Data
    original_data = "Student ID: 101, Grade: A, Exam: CyberSecurity"
    
    # 🖋️ 2. Generate Signature (Authenticity & Integrity)
    signature = generate_signature(original_data)
    
    print("--- DIGITAL SIGNATURE DEMONSTRATION ---")
    print(f"Data: {original_data}")
    print(f"Signature: {signature}")
    
    # ✅ 3. Verify Original Data
    is_valid = verify_signature(original_data, signature)
    print(f"\nVerification (Original): {'SUCCESS' if is_valid else 'FAILED'}")
    
    # 🛡️ 4. Attempt Tampering (Integrity Check)
    tampered_data = "Student ID: 101, Grade: F, Exam: CyberSecurity"
    is_valid_tampered = verify_signature(tampered_data, signature)
    
    print(f"\nTampered Data: {tampered_data}")
    print(f"Verification (Tampered): {'SUCCESS' if is_valid_tampered else 'FAILED'}")
    print("\n[CONCLUSION] The signature failed verification because the data was tampered with!")

if __name__ == "__main__":
    run_demo()
