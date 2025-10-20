# Secure File Sharing in Cloud using DNA Cryptography and Attribute-Based Access Control

## Overview
A Python-Flask based secure cloud file sharing system that integrates **DNA Cryptography** with **Attribute-Based Access Control (ABAC)** to protect sensitive data during cloud storage and sharing operations.

## Objective
Implement a multi-layered security framework combining bio-inspired DNA encryption with policy-driven access control to ensure confidentiality, integrity, and secure file sharing in cloud environments.

---

## Key Features

- **DNA-Based Encryption**: Bio-inspired cryptographic algorithm using nucleotide base encoding (A, T, G, C)
- **Attribute-Based Access Control (ABAC)**: Policy-driven fine-grained access management
- **Flask Web Application**: User-friendly interface for file upload/download operations
- **Cloud Storage Integration**: Secure encrypted file storage with credential management
- **Session Management**: Token-based authentication for secure user sessions
- **Multi-User Support**: Registration, login, and role-based access control

---

## System Architecture

### Three-Layer Security Model

#### 1. **Data Owner (Sender)**
- Registers and logs into the web application
- Uploads files through dashboard interface
- System applies DNA cryptography encryption
- Defines access control attributes (role, department, clearance)
- Encrypted file stored in cloud with ABAC policy

#### 2. **Cloud Server**
- Stores encrypted files with unique identifiers
- Enforces ABAC policy checks before file retrieval
- Maintains zero-knowledge architecture (cannot decrypt files)
- Manages user credentials and session tokens

#### 3. **Data User (Receiver)**
- Authenticates via login system
- Requests file access through dashboard
- ABAC policy validates user attributes
- Downloads and decrypts file locally using DNA decryption

---

## DNA Cryptography Implementation

### DNA Encoding Scheme
Binary file data is converted to DNA nucleotide sequences:

| Binary | DNA Base |
|--------|----------|
| 00     | A (Adenine) |
| 01     | T (Thymine) |
| 10     | G (Guanine) |
| 11     | C (Cytosine) |

### Encryption Process (`dna_crypto.py`)
1. Read file data and convert to binary stream
2. Apply 2-bit binary to DNA base mapping
3. Perform DNA complementary operations (A↔T, G↔C)
4. Apply XOR operations with DNA key sequence
5. Generate encrypted DNA cipher text
6. Store as `.txt` encrypted file

### Decryption Process
1. Retrieve encrypted DNA sequence
2. Apply reverse XOR with user's DNA key
3. Apply complementary base reversal
4. Convert DNA sequence back to binary
5. Reconstruct original file data

---

## Attribute-Based Access Control (ABAC)

### Policy Module (`abac.py`)
Implements attribute-based policy evaluation engine:

**Attribute Types:**
- **User Role**: Admin, Manager, Employee, Guest
- **Department**: Finance, HR, Engineering, Operations
- **Clearance Level**: Confidential, Secret, Top-Secret
- **Time-Based**: Access windows and expiration
- **Location**: IP-based geographic restrictions

**Policy Example:**
```python
policy = {
    "file_id": "encrypted_upload_1757163257.txt",
    "allowed_roles": ["Manager", "Admin"],
    "department": "Finance",
    "clearance_level": "Confidential"
}
```

Access is granted only when user attributes satisfy ALL policy conditions.

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| **Backend** | Python 3.x, Flask |
| **Encryption** | Custom DNA Cryptography Module |
| **Access Control** | ABAC Policy Engine |
| **Frontend** | HTML, CSS, Jinja2 Templates |
| **Authentication** | Token-based (pickle storage) |
| **Cloud Storage** | Google Drive API / AWS S3 |
| **Credentials** | JSON-based secure storage |
| **Environment** | Python Virtual Environment (venv) |

---

## Project Structure

```
secure-file-sharing-cloud/
│
├── templates/                    # HTML Templates
│   ├── base.html                # Base template with navigation
│   ├── login.html               # User login page
│   ├── register.html            # User registration page
│   ├── dashboard.html           # File upload/download dashboard
│   └── error.html               # Error handling page
│
├── venv/                        # Python virtual environment
│   ├── Lib/                     # Installed packages
│   └── Scripts/                 # Activation scripts
│
├── app.py                       # Main Flask application
├── main.py                      # Alternative entry point
├── abac.py                      # ABAC policy engine
├── dna_crypto.py                # DNA cryptography module
│
├── credentials.json             # Cloud storage credentials
├── token.pickle                 # Session authentication token
├── pyenv.cfg                    # Python environment config
├── .gitignore                   # Git ignore rules
│
├── sample.txt                   # Sample test file
├── encrypted_sample.txt         # Encrypted test output
├── encrypted_upload_*.txt       # User encrypted uploads
└── downloaded_encrypted_sample.txt
```

---

## Installation & Setup

### Prerequisites
```bash
Python 3.8 or higher
pip package manager
Google Cloud / AWS account for storage
```

### Step 1: Clone Repository
```bash
git clone https://github.com/srilekha2711/Secure-file-sharing-in-cloud-using-DNA-cryptography-and-Attribute-Based-Access-Control-.git
cd secure-file-sharing-cloud
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
```

### Step 3: Activate Virtual Environment
**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### Step 4: Install Dependencies
```bash
pip install flask
pip install google-auth google-auth-oauthlib google-auth-httplib2
pip install google-api-python-client
pip install cryptography
```

### Step 5: Configure Cloud Credentials
1. Create Google Cloud project or AWS account
2. Download credentials and save as `credentials.json`
3. Place in project root directory

### Step 6: Run Application
```bash
python app.py
```

Application will start at: `http://127.0.0.1:5000`

---

## Usage Guide

### For File Owners (Uploaders)

1. **Register Account**
   - Navigate to `/register`
   - Enter username, password, and attributes (role, department)
   - Submit registration

2. **Login**
   - Navigate to `/login`
   - Enter credentials
   - Redirected to dashboard

3. **Upload File**
   - Select file from dashboard
   - Define access policy attributes
   - Click "Upload & Encrypt"
   - System encrypts using DNA cryptography
   - Encrypted file stored in cloud with ABAC policy

### For File Receivers (Downloaders)

1. **Login**
   - Authenticate with credentials

2. **Request File Access**
   - Browse available files in dashboard
   - Select desired file
   - System validates your attributes against policy

3. **Download & Decrypt**
   - If authorized, download encrypted file
   - System automatically decrypts using DNA module
   - Original file restored locally

---

## Security Features

### DNA Cryptography Advantages
- **High Complexity**: 4-base encoding increases key space exponentially
- **Quantum Resistance**: Bio-inspired algorithms resist quantum attacks
- **Complementary Base Pairing**: Natural DNA rules (A↔T, G↔C) add security layer
- **Unique Key Generation**: Each file uses unique DNA key sequence

### ABAC Security Benefits
- **Fine-Grained Control**: Attribute-level policy enforcement
- **Dynamic Access**: Real-time policy evaluation
- **Context-Aware**: Time, location, role-based restrictions
- **Policy Flexibility**: Easy to update access rules without code changes

### Zero-Knowledge Architecture
- Cloud server cannot decrypt files
- Encryption/decryption occurs client-side
- Even compromised server doesn't expose plaintext
- Token-based session management prevents unauthorized access

---

## Code Modules Explanation

### `app.py` - Flask Application
Main web server handling:
- Route definitions (`/login`, `/register`, `/dashboard`, `/upload`, `/download`)
- Session management
- File upload/download processing
- Integration with `dna_crypto.py` and `abac.py`

### `dna_crypto.py` - DNA Cryptography
Core encryption module:
```python
def dna_encrypt(file_data, dna_key):
    # Convert to binary
    # Map to DNA bases
    # Apply complementary operations
    # Return encrypted DNA sequence
    
def dna_decrypt(encrypted_data, dna_key):
    # Reverse DNA operations
    # Convert back to binary
    # Return original file data
```

### `abac.py` - Access Control Engine
Policy enforcement module:
```python
def evaluate_policy(user_attributes, file_policy):
    # Check role match
    # Validate department
    # Verify clearance level
    # Return access decision (Allow/Deny)
```

### Templates - User Interface
- `base.html`: Common layout with navbar and footer
- `login.html`: User authentication form
- `register.html`: New user registration with attributes
- `dashboard.html`: File management interface with upload/download
- `error.html`: Custom error messages

---

## Testing

### Sample Test Flow
1. Run application: `python app.py`
2. Register user with role "Manager", department "Finance"
3. Login and upload `sample.txt`
4. Set policy: Role="Manager", Department="Finance"
5. File encrypted as `encrypted_upload_*.txt`
6. Logout and login as different user
7. Attempt download (should fail if attributes don't match)
8. Login as authorized user
9. Download and verify decryption

---

## Future Enhancements

- [ ] Multi-cloud support (AWS S3, Azure Blob)
- [ ] Advanced DNA encoding (3-bit, 4-bit schemes)
- [ ] Machine learning-based anomaly detection
- [ ] Blockchain audit trail for access logs
- [ ] Mobile application (Android/iOS)
- [ ] Real-time policy updates via admin panel
- [ ] Integration with enterprise SSO (SAML, OAuth)
- [ ] File versioning and rollback
- [ ] Automated key rotation mechanism

---

## Troubleshooting

**Issue**: `credentials.json not found`  
**Solution**: Download Google Cloud credentials and place in root directory

**Issue**: `Module not found: flask`  
**Solution**: Activate virtual environment and run `pip install flask`

**Issue**: Token expired  
**Solution**: Delete `token.pickle` and re-authenticate

**Issue**: Decryption fails  
**Solution**: Verify DNA key matches encryption key used during upload

---

## Contributing
Contributions welcome! Please fork the repository and submit pull requests.

---

## License
This project is licensed under the MIT License.

---

## Contact
For questions or collaboration:
- GitHub: [@srilekha2711](https://github.com/srilekha2711)
- Project Issues: [Submit Issue](https://github.com/srilekha2711/Secure-file-sharing-in-cloud-using-DNA-cryptography-and-Attribute-Based-Access-Control-/issues)

---

## Implementation Summary

This project successfully combines **biological cryptography** (DNA encoding) with **policy-based security** (ABAC) to create a robust cloud file sharing system. The Flask-based architecture ensures ease of use while maintaining strong security through client-side encryption and zero-knowledge server design.

**Key Achievement**: Multi-layered defense where even cloud provider compromise cannot expose plaintext data, while ABAC ensures only authorized users with correct attributes can access decryption keys.
