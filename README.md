# Fast5K - Taiwan Runner Registration Tool

## Quick Start

### 1. Install Dependencies

```bash
# Clone the repository
git clone <repository-url>
cd fast5k-proj

# Install Python dependencies using uv (recommended)
uv sync

# Alternative: Install with pip
pip install -e .
```

**Dependencies installed:**
- `playwright` - Web automation (handles the actual registration)
- `requests` - HTTP client 
- `click` - Command line interface
- `gradio` - Web interface (optional)

### 2. Configure Your Registration

Edit the configuration file:

```bash
# Open config file
nano fast5k/config.py
```

**Required fields to customize:**
```python
@dataclass
class RegistrationConfig:
    # Personal Information
    name: str = "王志堅"              # ← Change to your name
    sex: str = "man"                  # ← "man" or "woman" 
    birthday: str = "1994-5-15"       # ← YYYY-M-D format
    
    # Identity
    certificate_no: str = "A109728019" # ← Your Taiwan ID number
    
    # Contact Information  
    mobile: str = "0912345678"        # ← Your mobile number
    email: str = "test@example.com"   # ← Your email
    
    # Address
    city: str = "新北市"              # ← Your city
    district: str = "板橋區"          # ← Your district  
    address: str = "中山路一段88號"    # ← Your address
    
    # Emergency Contact
    emergency_contact: str = "林春嬌"     # ← Emergency contact name
    emergency_tel: str = "0987654321"    # ← Emergency contact phone
    emergency_relationship: str = "配偶"  # ← Relationship (配偶/父親/母親/etc.)
    
    # Registration Preferences
    group_preference: List[str] = ["C", "D", "E", "B", "A"]  # ← Preferred group order
```

**Validate your configuration:**
```bash
uv run python -m fast5k.main validate-config
```

### 3. Run Registration Job

**Immediate registration:**
```bash
uv run python -m fast5k.main run-config
```

**Scheduled registration:**
```python
# In config.py, set start time
start_time: Optional[str] = "09:00:00"  # Start at 9 AM today
# or
start_time: Optional[str] = "2025-01-15 09:00:00"  # Specific date and time
```

Then run:
```bash
uv run python -m fast5k.main run-config
```

---

## Command Line Interface

### Core Commands

```bash
# Run registration with config.py settings
uv run python -m fast5k.main run-config

# Validate your configuration
uv run python -m fast5k.main validate-config

# Get configuration help
uv run python -m fast5k.main config-help

# Run with custom parameters (bypass config.py)
uv run python -m fast5k.main register --name "張小明" --mobile "0923456789" --email "test@example.com"
```

### Advanced Options

```bash
# Ignore "group full" status (for testing)
uv run python -m fast5k.main run-config --ignore-full

# Skip validation (use only if config already validated)
uv run python -m fast5k.main run-config --skip-validation

# Run with custom group preference
uv run python -m fast5k.main register --groups "A,B,C"
```

---

## Web Server Interface

Launch the web interface for easier configuration management and monitoring:

```bash
uv run python -m fast5k.main gradio
```

**Default access:** http://localhost:7860

**Custom server settings:**
```bash
# Bind to specific host/port
uv run python -m fast5k.main gradio --host 0.0.0.0 --port 8080

# Enable sharing (creates public URL)
uv run python -m fast5k.main gradio --share

# Debug mode
uv run python -m fast5k.main gradio --debug
```

### Web Interface Features

1. **Configuration Management**
   - Create and save multiple user configurations
   - Validate settings in real-time
   - Preview registration data

2. **Registration Scheduling**
   - Schedule registration jobs for future times
   - Monitor job status and progress
   - View registration history

3. **Multi-User Support**
   - Manage multiple user profiles
   - Bulk registration capabilities
   - Configuration templates

---

## Configuration Examples

### Quick Morning Registration
```python
def quick_morning_registration() -> RegistrationConfig:
    config = RegistrationConfig()
    config.start_time = "09:00:00"
    config.group_preference = ["A", "B", "C", "D", "E"]  # Try premium first
    return config
```

### Group Strategy Examples
```python
# Conservative (easier groups first)
group_preference = ["E", "D", "C", "B", "A"]

# Aggressive (premium groups first)  
group_preference = ["A", "B", "C", "D", "E"]

# Balanced (middle groups first)
group_preference = ["C", "B", "D", "A", "E"]
```

---

## Troubleshooting

### Common Issues

**"Configuration validation failed"**
```bash
# Check what's wrong
uv run python -m fast5k.main validate-config

# Common fixes:
# - Taiwan ID must be exactly 10 characters
# - Email must contain @ symbol  
# - Birthday format: YYYY-M-D (not YYYY-MM-DD)
# - Mobile number: start with 09
```

**"Browser not found"**
```bash
# Install Playwright browsers
uv run playwright install chromium
```

**"Import error"** 
```bash
# Ensure you're in project root and using uv
cd fast5k-proj
uv run python -m fast5k.main run-config
```

### Debug Mode

Enable detailed logging:
```bash
# Check logs directory
ls storage/logs/

# View recent requests
cat storage/logs/requests.db
```

---

## Project Structure

```
fast5k-proj/
├── fast5k/
│   ├── config.py          # ← Edit this file for your settings
│   ├── main.py            # CLI entry point  
│   ├── gradio_server.py   # Web interface
│   └── core/              # Core registration logic
├── storage/               # Logs and saved configurations
├── tests/                 # Test files
└── pyproject.toml         # Project dependencies
```

