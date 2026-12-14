\# RetailPulse AI



\*\*AI-Powered Retail Intelligence \& Analytics Platform\*\*



RetailPulse AI is a full-stack retail analytics platform designed to transform historical retail transaction data into actionable business insights. It combines sales analytics, customer segmentation, product intelligence, demand forecasting, inventory recommendations, and an AI-powered business copilot in one interactive dashboard.



\## Features



\- \*\*Sales Analytics:\*\* Revenue, orders, units sold, average order value, monthly trends, and country-level performance.

\- \*\*Product Intelligence:\*\* Product performance, sales contribution, and unusual transaction analysis.

\- \*\*Customer Intelligence:\*\* RFM-based customer segmentation, including Champions, Loyal Customers, At Risk, Potential Loyalists, Hibernating, and Recent Customers.

\- \*\*Demand Forecasting:\*\* Statistical and machine-learning forecasting models with model evaluation and uncertainty analysis.

\- \*\*Inventory Intelligence:\*\* Stock coverage, reorder points, replenishment recommendations, and inventory risk prioritization.

\- \*\*AI Business Copilot:\*\* Gemini-powered natural-language questions about business performance.

\- \*\*Persistent Conversations:\*\* PostgreSQL-backed AI conversation history.

\- \*\*Global Navigation Search:\*\* Quickly navigate between dashboard modules.



\## Technology Stack



| Layer | Technologies |

|---|---|

| Frontend | React, TypeScript, Vite |

| Styling | Tailwind CSS |

| Charts | Recharts |

| Backend | Python, FastAPI |

| Data Processing | Pandas, NumPy |

| Forecasting | Statistical and Machine Learning Models |

| AI | Google Gemini API |

| Database | PostgreSQL, SQLAlchemy |

| Visualization | Matplotlib, Seaborn |



\## Project Architecture



```text

RetailPulse-AI/

├── backend/

│   ├── main.py

│   ├── database.py

│   ├── models.py

│   ├── business\_context.py

│   └── gemini\_service.py

├── frontend/

│   ├── src/

│   │   ├── components/

│   │   ├── pages/

│   │   ├── services/

│   │   └── App.tsx

│   └── package.json

├── data/

│   ├── raw/

│   └── processed/

├── reports/

│   └── visualizations/

├── requirements.txt

└── README.md

```



\## Dataset



This project uses the \*\*UCI Online Retail II\*\* dataset, containing historical transactions from 2009 to 2011.



The original dataset contains approximately 1.07 million transaction records.



After data cleaning and preparation:



\- Cleaned transaction records: 1,007,913

\- Historical revenue: £20.48 million

\- Units sold: 11.21 million

\- Orders: 40,077

\- Identified customers: 5,878

\- Unique products: 4,917



All business metrics represent historical dataset analysis, not live retail operations.



The original dataset is available from the \[UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii).



\## Installation and Setup



\### 1. Clone the repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd RetailPulse-AI

```



\### 2. Set up Python environment



```bash

python -m venv venv

```



Activate it on Windows:



```powershell

.\\venv\\Scripts\\Activate.ps1

```



Install dependencies:



```bash

pip install -r requirements.txt

```



\### 3. Configure environment variables



Create a `.env` file in the project root using `.env.example` as a template.



Configure:



```env

DATABASE\_URL=postgresql+psycopg://postgres:YOUR\_PASSWORD@localhost:5432/retailpulse\_db

GEMINI\_API\_KEY=YOUR\_GEMINI\_API\_KEY

```



Never commit your actual `.env` file or API credentials.



\### 4. Set up PostgreSQL



Install PostgreSQL and create the database:



```sql

CREATE DATABASE retailpulse\_db;

```



Create the `conversations` and `messages` tables using the SQL schema provided in the project setup instructions.



\### 5. Start the backend



From the project root:



```bash

uvicorn backend.main:app --reload

```



Backend API:



`http://127.0.0.1:8000`



Interactive API documentation:



`http://127.0.0.1:8000/docs`



\### 6. Start the frontend



Open another terminal:



```bash

cd frontend

npm install

npm run dev

```



Frontend:



`http://localhost:5173`



\## Important Data Notes



\- Large intermediate datasets may be excluded from GitHub to keep the repository manageable.

\- The backend requires the processed analysis and forecasting CSV files in their expected locations under `data/processed/`.

\- Inventory stock quantities and supplier lead times are simulated inputs because the original dataset does not contain real inventory records.

\- Forecasts are experimental and based on historical transaction patterns.

\- The application is currently designed as a local single-user prototype. Authentication and multi-user access control are not implemented.



\## Future Improvements



\- Cloud deployment and production database hosting.

\- Authentication and role-based access control.

\- Automated data ingestion and refresh pipelines.

\- Real-time inventory integration.

\- Advanced forecasting and model monitoring.

\- Expanded AI-powered business recommendations.



\## Author



Developed as a full-stack retail intelligence and data science portfolio project.
