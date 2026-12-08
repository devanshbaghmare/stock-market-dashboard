
# Stock Market Dashboard

A Python-based Stock Market Dashboard that displays historical stock market information using the Alpha Vantage API.

## Features

- Search stocks using stock symbols
- Fetch daily historical stock data
- Display closing, highest and lowest prices
- Calculate daily price and percentage changes
- Interactive stock price chart using Plotly
- Display the last 10 days of stock history
- Download historical stock data as CSV
- Cache stock data for 24 hours
- Handle invalid stock symbols
- Sample data fallback when API data is unavailable

## Technologies Used

- Python
- Flask
- Pandas
- Plotly
- HTML
- CSS
- Alpha Vantage API

## Project Structure

```text
Stock-Market-Dashboard/
│
├── app.py
├── stock_api.py
├── sample_data.py
├── api_test.py
├── test_api.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   └── index.html
│
├── static/
│   └── style.css
│
└── cache/
```

## Installation

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Open the project folder:

```bash
cd Stock-Market-Dashboard
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Set your Alpha Vantage API key.

PowerShell:

```powershell
$env:ALPHA_VANTAGE_API_KEY="YOUR_API_KEY"
```

5. Run the application:

```bash
python app.py
```

6. Open your browser:

```text
http://127.0.0.1:5000/
```

## API

This project uses the Alpha Vantage API for daily historical stock market data.

Get an API key from:

https://www.alphavantage.co/support/#api-key

## Disclaimer

This project is created for educational purposes. Stock data is historical and may not represent real-time market prices.
