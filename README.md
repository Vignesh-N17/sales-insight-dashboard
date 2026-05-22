# Sales Insight Platform

A complete, high-end multi-page Sales Forecasting and Performance Dashboard built with **Python**, **Streamlit**, and **Facebook Prophet**. The platform analyzes historical sales data, aggregates metrics by product line and geographic region, and projects future revenue with 95% confidence intervals using machine learning.

---

## Features

- **Dynamic Data Injection**: Upload custom sales CSV files with on-the-fly structure validation. Falls back to a rich, pre-generated 2-year daily sales dataset.
- **Glassmorphic UI Design**: Curated dark theme palette, geometric typography using Google Fonts (Outfit), smooth transitions, custom buttons, and clean container layouts.
- **Executive Overview**: Summarized high-level metrics (Total Revenue, Best Product, Best Region, Growth Rate) alongside interactive, multi-aggregation (Daily/Weekly/Monthly) historical sales area charts.
- **Granular Product Analysis**: Multi-select filtering across product lines, donut charts showing revenue share, and dual-axis chart structures comparing units sold vs. gross value.
- **Market & Region Profiling**: Grouped comparative product splits per region, hierarchical Sunburst layouts showing regional market structure, and an interactive KPI ranking grid.
- **Prophet Predictive Forecasting**: Tailored projections for 30, 60, and 90-day horizons. Plots actual historical figures, historical model fit, and projected future trends flanked by translucent 95% confidence bands.
- **Flexible Exporter**: Preview forecasted tables and download results as standardized CSVs (configured for future-only or combined history/future datasets).

---

## Directory Structure

```text
sales_dashboard/
├── .streamlit/
│   └── config.toml        # Custom Streamlit UI configurations (Dark Theme)
├── data/
│   └── sales_data.csv     # Pre-generated 2-year sample sales dataset
├── pages/
│   ├── overview.py        # Executive KPI dashboard and sales trend page
│   ├── products.py        # Product line comparisons and revenue share page
│   ├── regions.py         # Regional breakdown and market share structure page
│   ├── forecast.py        # Prophet forecasting interface with interactive charts
│   └── export.py          # Data export engine with configuration settings
├── utils/
│   ├── data_loader.py     # CSV loading, dataset generator, validator, CSS injector
│   └── forecaster.py      # Prophet fitting, future dataframe, and caching engine
├── app.py                 # Central dashboard controller and uploader shell
├── requirements.txt       # Project python dependencies
└── README.md              # Documentation and instruction manual
```

---

## Installation & Setup

### Prerequisites
- Python 3.9 or higher installed on your system.

### 1. Clone or Move to the Directory
Ensure you are in the root directory:
```bash
cd "sales_dashboard"
```

### 2. Set Up a Virtual Environment (Optional but Recommended)
For Unix/macOS:
```bash
python3 -m venv venv
source venv/bin/activate
```
For Windows:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
Install all required libraries using the package manager:
```bash
pip install -r requirements.txt
```
*Note: Facebook Prophet installs Pre-compiled C++ binaries on Windows. The setup process handles this automatically via wheel installation.*

---

## Running the Application

To fire up the local development server:
```bash
streamlit run app.py
```
Upon execution, a browser window will automatically open at `http://localhost:8501`.

---

## Dashboard Pages & Interaction Design

### 1. Overview Page
- **KPI Summary Cards**: Display total cumulative revenue, top product, top region, and YoY/MoM growth rate. Cards feature glassmorphism designs with thin glowing borders that highlight positive (green) or negative (red) growth.
- **Area Trend Chart**: A smooth spline line and indigo translucent fill showing revenue growth. Toggle aggregations (Daily, Weekly, Monthly) via the top-right control.

### 2. Product Performance
- **Filters**: Add/remove specific product lines via the multi-select dropdown.
- **Donut Chart**: High-end color-coded segment slice illustrating overall product revenue contributions.
- **Dual Axis Chart**: Compares total sales revenue (blue bars, Y1 axis) with total units sold (pink line, Y2 axis) for the selected products to identify high-volume vs. high-margin categories.

### 3. Region Analysis
- **Sunburst Chart**: Interactive multi-level ring diagram showing region-to-product sales distribution. Clicking a region expands it to show the precise product revenue shares within that market.
- **Grouped Bar Chart**: Dynamic vertical bars comparing product performance across different geographical regions side-by-side.

### 4. Forecasting
- **Target Selection**: Pick the target product line or choose "Total Sales" to forecast the aggregate business.
- **Horizon Selection**: Slide between 30, 60, and 90 days.
- **Visualization**: Dark slate canvas containing gray dots/lines for actual historical sales, a dashed lavender line for the model's historical training fit, and a bright indigo line for future predictions, bounded by a semi-transparent indigo shadow representing the 95% confidence interval.

### 5. Export Data
- **Configurations**: Toggle between exporting "Future Projections Only" (clean forecast dataset) or "Combined (Historical Fit + Future Projections)" for audit trailing.
- **Preview Table**: Interactive table displaying exact dates, predicted values, confidence boundaries, and de-seasonalized trend lines.
- **Download**: Prompts a system file save window to export the active forecast directly into a local `.csv` file.
