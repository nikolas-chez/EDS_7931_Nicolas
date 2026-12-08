# Ozone After Hours

## Statistical Analysis of Diurnal Ground-Level Ozone Patterns

A Flask-based research application analyzing hourly ground-level ozone concentrations at CASTNET station NEC602 in Wyoming, USA, throughout 2024.

## Research Question

How do hourly ground-level ozone concentrations vary throughout 2024 at CASTNET station NEC602, and how are these variations associated with temperature, solar radiation, and relative humidity?

## Dataset

- **Provider:** U.S. Environmental Protection Agency (EPA), CASTNET
- **Station:** NEC602
- **Location:** Newcastle, Weston County, Wyoming, USA
- **Period:** January–December 2024
- **Primary dataset:** 8,021 observations (QA_CODE 3)
- **Sensitivity dataset:** 8,693 observations (QA_CODE 1 and 3)

**Sources:**
- https://www.epa.gov/castnet/download-data
- https://www.epa.gov/castnet/data-use-and-citation

## Methodology

The research pipeline consists of eight stages:

1. Load
2. Standardize
3. Filter
4. Clean
5. Analyze
6. Visualize
7. Present
8. Export

The primary analysis uses Level 3 validated observations. Sensitivity analysis includes eligible Level 1 and Level 3 observations. Outliers are flagged using the IQR method and are not automatically removed.

## Visualizations

- Hourly ozone profile
- Monthly ozone variation
- Sunlit versus non-sunlit comparison
- Ozone versus temperature
- Daily ozone progression animation
- Monthly ozone heatmap animation

Generated graphs are stored in `outputs/static/graphs/`. Animation files are stored in `outputs/animations/`. The application also uses graph images in `static/images/graphs/`.

## Technologies

- Python and Flask
- Flask-WTF
- Flask-SQLAlchemy
- Flask-Login
- SQLite
- Pandas and NumPy
- Matplotlib, SciPy, and Pillow

## Installation

### 1. Create and activate a virtual environment

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Set the Flask secret key

```powershell
$env:SECRET_KEY = [guid]::NewGuid().ToString() + [guid]::NewGuid().ToString()
```

### 4. Run the application

```powershell
py app.py
```

Open the application in your browser:

http://127.0.0.1:5000

If port 5000 is already occupied, configure the application to use another available port before running it.

Create an account through the Sign Up page to access the application.

## Project Structure

```text
EDS_7931_Nicolas/
│
├── app.py
├── forms.py
├── models.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── NEC602_2024_cleaned.csv
│   └── NEC602_2024_sensitivity.csv
│
├── research/
│   ├── research_pipeline.py
│   └── research_visuals.py
│
├── outputs/
│   ├── animations/
│   └── static/
│       └── graphs/
│
├── static/
│   ├── css/
│   ├── fonts/
│   └── images/
│
└── templates/
```

## Data Integrity

The analysis uses actual EPA CASTNET observations. Quality flags, missing records, filtering decisions, and sensitivity checks are considered. Correlations indicate associations and do not establish causation.

## Author

**Franchesca Nicolas**  
BSECE 1B  
Technological University of the Philippines

**Academic Research Project – Environmental Data Science**