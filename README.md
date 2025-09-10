# 🏠 Home Credit Risk Dashboard  

An interactive **Streamlit dashboard** for analyzing the Home Credit Default Risk dataset.  
The app provides insights into applicant demographics, household profiles, financial health, and key correlations driving default risk.  

---

## 📌 Features  

- **Home Page**  
  - Creative landing page with portfolio KPIs, donut chart, and hotspots.  
- **Overview & Data Quality**  
  - Missing values, duplicates, and data integrity check.  
- **Target & Risk Segmentation**  
  - Default vs. non-default segmentation, distributions, and risk heatmaps.  
- **Demographics & Household Profile**  
  - Gender, family, children, housing, and age-related risk patterns.  
- **Financial Health & Affordability**  
  - Income, credit, annuity, DTI, LTI analysis and thresholds.  
- **Correlations & Drivers**  
  - Feature correlations with target, scatter plots, pairplots, and drivers.  
- **Global Filters**  
  - Sidebar filters: gender, family, education, housing, age, employment, and income brackets.  

---

## 📂 Project Structure  
Home_Credit_Dashboard/
│
├── Home.py # Main app file
│
├── Pages/ # Individual dashboard pages
│ ├── page1_overview.py
│ ├── page2_segmentation.py
│ ├── page3_demographics.py
│ ├── page4_financials.py
│ ├── page5_correlations.py
│
├── utils/ # Helper utilities
│ └── load_data.py # Data loader
│
├── data/ # (Optional) store dataset locally
│ └── application_data.csv
│
└── README.md # Project documentation


---

## ⚙️ Installation  

1. Clone the repository:  
   ```bash
   git clone https://github.com/yourusername/Home_Credit_Dashboard.git
   cd Home_Credit_Dashboard

2. Create a virtual environment & activate it:

python -m venv venv
source venv/bin/activate   # On Linux/Mac
venv\Scripts\activate      # On Windows

3. Install dependencies:

pip install -r requirements.txt

▶️ Usage
Run the Streamlit app:

streamlit run Home.py

The dashboard will open in your browser at:
👉 http://localhost:8501

📊 Dataset

This project uses the Home Credit Default Risk dataset from Kaggle:
🔗 Dataset Link

Save application_train.csv inside the data/ folder and update load_data.py accordingly.

📌 Requirements

Key Python libraries:

streamlit
pandas
numpy
plotly
matplotlib
seaborn

📷 Preview

✨ Credits

Developed with ❤️ using Streamlit and Plotly.
Dataset by Home Credit Group





