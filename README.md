# Metal Casting Foundry

> Smart Foundry ERP for EDCons (MKS) Castings Pvt. Ltd.

A comprehensive Frappe/ERPNext application designed for metal casting foundries. This application provides end-to-end tracking of the foundry process from raw material to finished goods delivery.

## Features

### Core Workflows

- **Pattern & Sales Order Management**
  - Marking-wise & Set-wise Sales Orders
  - Auto Set ID generation
  - Automatic pattern reservation or Foundry Pattern Request creation
  - Recoverable pattern billing

- **Material Management**
  - Raw Material QC (Foundry Raw Material QC)
  - Customer-Owned Material tracking (Foundry Customer Material)
  - Company vs. Customer Material isolation
  - Single-deduction melting via Foundry Heat

- **Traceable Production Flow**
  ```
  Foundry Sand Batch → Foundry Heat → Foundry Test Bar QC → 
  Foundry Moulding → Foundry Pouring Entry → Foundry Shakeout Lot (HEAT-WO) → 
  Foundry Operation Entry → Foundry Labour Entry → Foundry Load Test → 
  Foundry Final QC → Foundry Packing Entry → Delivery Note / Sales Invoice
  ```

- **3D Smart Foundry Control Tower**
  - Real-time WebGL Three.js factory visualization
  - 2D KPI fallback for compatibility

### Key DocTypes

| Category | DocTypes |
|----------|----------|
| **Core Production** | Foundry Heat, Foundry Moulding, Foundry Pouring Entry, Foundry Shakeout Lot |
| **Quality Control** | Foundry Test Bar QC, Foundry Final QC, Foundry Load Test, Foundry Raw Material QC |
| **Material Management** | Foundry Sand Batch, Foundry Customer Material, Foundry RM Test Parameter |
| **Labour & Maintenance** | Foundry Labour Entry, Foundry Weekly Maintenance, Foundry Maintenance Checklist |
| **Operations** | Foundry Operation Entry, Foundry Charge Allocation, Foundry Daily Production Report |
| **Reports** | Heat Yield & Metal Loss, Labour Payout Summary, Customer Wise Profitability, Final QC Summary |
| **Pages** | Foundry Control Tower, Foundry Shop Floor |

## Requirements

- Frappe/ERPNext v16 or higher
- Python 3.14+
- Bench environment

## Installation

### Prerequisites

Ensure you have a working Frappe Bench setup. If not, follow the [Frappe Bench Installation Guide](https://frappeframework.com/docs/user/en/installation).

### Step 1: Clone the Repository

```bash
cd /path/to/your/bench/apps
git clone https://github.com/Kunalgadgi/metal-casting-foundry.git casting_foundry
```

### Step 2: Install the App

```bash
cd /path/to/your/bench
bench --site <your-site> install-app casting_foundry
```

### Step 3: Run Migrations

```bash
bench --site <your-site> migrate
```

### Step 4: Build the App

```bash
bench build --app casting_foundry
```

### Step 5: Restart Bench

```bash
bench restart
```

## Configuration

After installation, configure the app via **Foundry Settings** DocType:

1. Navigate to `Foundry Settings` in the desk
2. Configure default parameters for:
   - Heat numbering
   - Sand batch management
   - Labour rates
   - QC parameters

## Usage

### Creating a New Heat

1. Go to `Foundry Heat` → New
2. Fill in the heat details (material, charge composition, etc.)
3. Save and submit

### Processing Labour Entries

1. Go to `Foundry Labour Entry` → New
2. Select the heat and operation
3. Enter labour details and quantities
4. Save and submit for payout calculation

### Running Reports

Access comprehensive reports from the **Foundry** module:

- Heat Yield and Metal Loss
- Labour Payout Summary
- Customer Wise Profitability
- Final QC Summary
- Packing and Dispatch Summary

## Development

### Setting Up Development Environment

```bash
cd /path/to/your/bench/apps/casting_foundry
# Create a virtual environment (if not using bench's)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt  # if requirements.txt exists
```

### Running Tests

```bash
cd /path/to/your/bench
bench --site <your-site> run-tests --app casting_foundry
```

### Code Style

This project uses Ruff for linting and formatting:

```bash
ruff check .
ruff format .
```

## Project Structure

```
casting_foundry/
├── casting_foundry/
│   ├── api/              # API endpoints and hooks
│   ├── doctype/          # Custom DocTypes
│   ├── page/             # Custom pages (Control Tower, Shop Floor)
│   ├── print_format/     # Print formats
│   ├── report/           # Custom reports
│   ├── number_card/      # Number cards for dashboard
│   ├── public/           # Static assets (CSS, JS, images)
│   └── workspace/        # Workspace configurations
├── fixtures/             # Data fixtures
├── templates/            # Jinja templates
├── hooks.py              # App hooks
├── modules.txt           # Module definitions
├── patches.txt           # Database patches
├── setup.py              # Setup configuration
└── pyproject.toml        # Project configuration
```

## License

See [license.txt](license.txt) for details.

## Support

For issues, questions, or contributions:

- **GitHub Issues**: [https://github.com/Kunalgadgi/metal-casting-foundry/issues](https://github.com/Kunalgadgi/metal-casting-foundry/issues)
- **Email**: gadgikunal202@gmail.com

## Changelog

See the [GitHub Releases](https://github.com/Kunalgadgi/metal-casting-foundry/releases) for version history.

---

Built with ❤️ using [Frappe Framework](https://frappeframework.com)
