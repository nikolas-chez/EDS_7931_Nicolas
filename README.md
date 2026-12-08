\# Ozone After Hours

\## Statistical Analysis of Diurnal Ground-Level Ozone Patterns



A Flask-based research application analyzing hourly ground-level ozone concentrations at CASTNET station NEC602 in Wyoming, USA, throughout 2024.



\## Research Question



How do hourly ground-level ozone concentrations vary throughout 2024 at CASTNET station NEC602, and how are these variations associated with temperature, solar radiation, and relative humidity?



\## Dataset



\- Provider: U.S. Environmental Protection Agency (EPA), CASTNET

\- Station: NEC602

\- Location: Newcastle, Weston County, Wyoming, USA

\- Period: January–December 2024

\- Primary dataset: 8,021 observations (QA\_CODE 3)

\- Sensitivity dataset: 8,693 observations (QA\_CODE 1 and 3)



Sources:

\- https://www.epa.gov/castnet/download-data

\- https://www.epa.gov/castnet/data-use-and-citation



\## Methodology



The research pipeline consists of eight stages:



1\. Load

2\. Standardize

3\. Filter

4\. Clean

5\. Analyze

6\. Visualize

7\. Present

8\. Export



The primary analysis uses Level 3 validated observations. Sensitivity analysis includes eligible Level 1 and Level 3 observations. Outliers are flagged using the IQR method and are not automatically removed.



\## Visualizations



\- Hourly ozone profile

\- Monthly ozone variation

\- Sunlit versus non-sunlit comparison

\- Ozone versus temperature

\- Daily ozone progression animation

\- Monthly ozone heatmap animation



\## Technologies



\- Python and Flask

\- Flask-WTF

\- Flask-SQLAlchemy

\- Flask-Login

\- SQLite

\- Pandas and NumPy

\- Matplotlib



\## Installation



Create and activate a virtual environment:



```powershell

py -m venv venv

.\\venv\\Scripts\\Activate.ps1

```



Install dependencies:



```powershell

pip install -r requirements.txt

```



Set the Flask secret key and run:



```powershell

$env:SECRET\_KEY = \[guid]::NewGuid().ToString() + \[guid]::NewGuid().ToString()

py app.py

```



Open http://127.0.0.1:5000 in your browser and create an account through Sign Up.



\## Project Structure



\- `app.py` – Flask application

\- `forms.py` – Application forms

\- `models.py` – Database models

\- `data/` – Research datasets

\- `research/` – Data processing and visualization modules

\- `static/` – CSS, fonts, images, graphs, and animations

\- `templates/` – HTML templates

\- `outputs/` – Research output directory



\## Data Integrity



The analysis uses actual EPA CASTNET observations. Quality flags, missing records, filtering decisions, and sensitivity checks are considered. Correlations indicate associations and do not establish causation.



\## Author



Franchesca Nicolas  

BSECE 1B  

Technological University of the Philippines



\*\*Academic Research Project – Environmental Data Science\*\*

