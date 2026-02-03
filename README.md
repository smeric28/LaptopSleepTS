# Python Development Environment

This is a Python development environment setup with best practices and common tools.

## Project Structure

```
├── src/                 # Source code
├── tests/              # Test files
├── docs/               # Documentation
├── requirements.txt    # Project dependencies
├── .gitignore         # Git ignore rules
└── README.md          # This file
```

## Sleep Diagnostics Tool

This project includes a comprehensive Windows Sleep Diagnostics tool with automatic repair functionality.

### Features

- **Comprehensive Diagnostics**: Detects common sleep issues including:
  - Active power requests preventing sleep
  - Wake timers that interrupt sleep
  - Devices that can wake the system
  - Sleep state availability issues
  - Hybrid sleep/hibernation problems

- **Automatic Repair**: Intelligently fixes detected issues:
  - Disables problematic wake timers
  - Configures USB selective suspend settings
  - Disables wake capability for problematic devices
  - Optimizes power plan settings
  - Disables hybrid sleep when problematic

- **Detailed Reporting**: Generates comprehensive JSON reports with:
  - Timestamp of diagnostics
  - Issues found and their details
  - Repairs attempted and their status

### Usage

#### Basic Usage
```bash
python src/main.py
```

#### Demo Mode
```bash
python auto_repair_demo.py
```

#### Test Mode
```bash
python test_run.py
```

### Auto Repair Functionality

The auto repair system automatically detects and fixes common sleep issues:

1. **Wake Timer Issues**: Disables wake timers in power plans
2. **Device Wake Issues**: Disables wake capability for mice, keyboards, network adapters
3. **USB Issues**: Disables USB selective suspend
4. **Hybrid Sleep Issues**: Disables hibernation and hybrid sleep
5. **Power Plan Optimization**: Applies optimal sleep settings

#### Supported Repairs

- **Wake Timers**: Automatically disabled in active power plan
- **USB Selective Suspend**: Disabled to prevent wake issues
- **Device Wake Capability**: Disabled for common problematic devices:
  - HID-compliant mice and keyboards
  - Network adapters (Ethernet, WiFi)
  - USB devices
  - Audio devices
- **Hybrid Sleep**: Disabled when causing issues
- **Power Plan Settings**: Optimized for better sleep behavior

#### Administrator Privileges

Some repairs require administrator privileges:
- Modifying power plan settings
- Disabling device wake capabilities
- Registry modifications for hibernation

Run as administrator for full functionality:
```bash
# Run PowerShell as Administrator
python src/main.py
```

### API Usage

```python
from src.main import SleepDiagnostics

# Create diagnostics instance
diag = SleepDiagnostics()

# Run diagnostics
issues = diag.run_diagnostics()

# Perform automatic repairs
if issues:
    repairs_count = diag.auto_repair()
    print(f"Performed {repairs_count} repairs")

# Generate report
report = diag.generate_report()
```

## Setup Instructions

1. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

2. **Activate the virtual environment:**
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Development Tools

This environment includes:
- **pytest**: Testing framework
- **black**: Code formatter
- **flake8**: Linting tool
- **mypy**: Type checking
- **pytest-cov**: Coverage reporting

## Usage

- Run tests: `pytest`
- Format code: `black .`
- Lint code: `flake8`
- Type check: `mypy src/`
- Run diagnostics: `python src/main.py`
- Run auto repair demo: `python auto_repair_demo.py`

## Testing

Run the test suite:
```bash
pytest tests/
```

Run specific auto repair tests:
```bash
pytest tests/test_main.py::TestSleepDiagnostics::test_auto_repair_with_wake_timers -v
pytest tests/test_main.py::TestSleepDiagnostics::test_auto_repair_with_wake_devices -v
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License.