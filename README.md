# 📊 Billing Analytics – Sales & Revenue Analysis

A Python-based Sales and Billing Analytics system that analyzes retail sales data, generates business insights, visualizes revenue trends, and automatically sends project execution reports through Gmail.

## 🚀 Project Overview

Billing Analytics is designed to simplify retail sales analysis through Python, Pandas, and MySQL.

The project analyzes sales revenue, branch performance, product returns, and billing patterns. It also includes an automated execution monitoring system that tracks individual Python modules and sends a professional HTML execution report through Gmail.

## ✨ Key Features

- **Date-wise Revenue Analysis** – Analyze revenue trends over time.
- **Branch-wise Revenue Analysis** – Compare sales performance across branches.
- **Sales Return Analysis** – Identify branches and records with high sales returns.
- **Total Bill Count** – Calculate the total number of bills.
- **Branch-wise Bill Count** – Analyze billing activity by branch.
- **Month-wise Bill Count** – Track monthly billing performance.
- **Status-wise Bill Count** – Analyze bills by return status.
- **Date-wise Bill Count** – Examine daily billing activity.
- **Sales Visualization** – Generate charts and graphical reports.
- **Execution Monitoring** – Track module start time, end time, runtime, and status.
- **Automated Gmail Reports** – Send HTML-formatted execution reports with success and failure details.
- **Streamlit Dashboard** – Present analytics through an interactive dashboard.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Pandas | Data processing and analysis |
| MySQL | Database management |
| MySQL Connector | Python–MySQL connectivity |
| Matplotlib | Data visualization |
| Streamlit | Interactive dashboard |
| SMTP / Gmail | Automated email reporting |
| Git & GitHub | Version control |

## 📁 Project Structure

```text
Billing-Analytics/
│
├── bill_count_analysis/
│   ├── total_bill_count.py
│   ├── branch_wise_bill_count.py
│   ├── month_wise_bill_count.py
│   ├── status_wise_bill_count.py
│   └── date_wise_bill_count.py
│
├── dashboard/
│   └── app.py
│
├── visualizations/
│
├── log/
│
├── main.py
├── utils.py
├── sales_visualization.py
├── datewise_revenue.py
├── branchwise_revenue.py
├── highest_sales_return.py
│
├── sales_data.csv
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Folder

```bash
cd Billing-Analytics
```

### 3. Create a Virtual Environment

```bash
py -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
py -m pip install -r requirements.txt
```

### 5. Configure MySQL

Create a MySQL database and save your local credentials in `json/config.json`.

Example:

```json
{
    "host": "localhost",
    "user": "root",
    "password": "YOUR_MYSQL_PASSWORD",
    "database": "YOUR_DATABASE_NAME"
}
```

Make sure the database contains the required `sales_data` table and columns.

**Security:** Never upload `json/config.json` or your database password to GitHub.

### 6. Configure Gmail Reporting

Create a Google App Password and configure your local `json/mail.json` file.

```json
{
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "YOUR_GMAIL@gmail.com",
    "receiver_email": "YOUR_GMAIL@gmail.com",
    "app_password": "YOUR_GOOGLE_APP_PASSWORD"
}
```

Keep `json/mail.json` private. Do not upload your App Password to GitHub.

## ▶️ How to Run the Project

### Run All Analytics Modules

```bash
py main.py
```

The main execution program runs the analysis modules and generates an execution summary.

### Launch the Streamlit Dashboard

```bash
py -m streamlit run dashboard/app.py
```

Open the local dashboard URL displayed in your terminal, normally:

```text
http://localhost:8501
```

## 📧 Automated Email Execution Report

After running the main program, the system sends an HTML-formatted execution report through Gmail.

The report includes:

- Project execution status (SUCCESS / FAILED)
- Project start and end time
- Total execution duration
- Total number of modules
- Successful module count
- Failed module count
- Individual module execution details
- Runtime of each module
- Rows loaded
- Data load count
- Error information

## 📈 Analytics Modules

| Module | Analysis |
|---|---|
| datewise_revenue.py | Date-wise revenue |
| branchwise_revenue.py | Branch-wise revenue |
| highest_sales_return.py | Sales return analysis |
| total_bill_count.py | Total bill count |
| branch_wise_bill_count.py | Branch-wise bill count |
| month_wise_bill_count.py | Monthly bill count |
| status_wise_bill_count.py | Status-wise bill count |
| date_wise_bill_count.py | Daily bill count |
| sales_visualization.py | Sales charts and visualization |

## 📋 Execution Logs

The application generates execution records for monitoring and debugging.

```text
execution_logs.json
log/
└── billing_execution.log
```

These files are generated locally and are excluded from GitHub through `.gitignore`.

## 🔐 Security

- Database credentials are stored in local configuration files.
- Gmail App Passwords are kept outside the repository.
- Sensitive configuration files are excluded through `.gitignore`.
- Never commit passwords, API keys, or private credentials.

## 🎯 Project Objectives

1. Automate retail sales and billing analysis.
2. Improve revenue and branch performance monitoring.
3. Identify sales return patterns.
4. Generate meaningful business visualizations.
5. Monitor Python module execution.
6. Automate professional email reporting.

## 🔮 Future Enhancements

- Advanced interactive analytics dashboard.
- Real-time sales monitoring.
- Predictive sales analysis using Machine Learning.
- Automated scheduled reports.
- More advanced business intelligence metrics.

## 👨‍💻 Author

**Rahul M**

B.Tech – Artificial Intelligence and Data Science

## ⭐ Support

If you find this project useful, consider giving the repository a ⭐ on GitHub.

---

**Billing Analytics – Turning Retail Sales Data into Business Insights.**
