
from flask import Flask, render_template, render_template_string, request, Response
import plotly.express as px
import requests

from sample_data import get_sample_data
from stock_api import get_historical_data, InvalidSymbolError

app = Flask(__name__)


# CSV Download Route
@app.route("/download")
def download_csv():

    symbol = request.args.get(
        "symbol", "AAPL"
    ).strip().upper()

    if not symbol:
        symbol = "AAPL"

    try:
        df = get_historical_data(symbol)

        csv_data = df.to_csv()

        return Response(
            csv_data,
            mimetype="text/csv",
            headers={
                "Content-Disposition":
                f"attachment; filename={symbol}_stock_data.csv"
            }
        )

    except InvalidSymbolError:
        return "Invalid stock symbol.", 404

    except (ValueError, requests.RequestException) as error:
        return f"Unable to download stock data: {error}", 400


# Home Dashboard Route
@app.route("/")
def home():

    symbol = request.args.get(
        "symbol", "AAPL"
    ).strip().upper()

    if not symbol:
        symbol = "AAPL"

    try:

        df = get_historical_data(symbol)

        if df.empty:
            raise ValueError("No stock data found.")

        data_source = "Live API Data (Daily Historical)"

    except InvalidSymbolError:

        return render_template_string("""
            <!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport"
                      content="width=device-width, initial-scale=1.0">
                <title>Stock Not Found</title>
                <style>
                    body {
                        background: #0b1120;
                        color: #e2e8f0;
                        font-family: Arial, sans-serif;
                        display: flex;
                        justify-content: center;
                        align-items: center;
                        min-height: 100vh;
                        margin: 0;
                    }

                    .error-card {
                        background: #151f32;
                        padding: 35px;
                        border-radius: 12px;
                        text-align: center;
                        max-width: 400px;
                        border: 1px solid #334155;
                    }

                    h2 {
                        color: #ef4444;
                    }

                    p {
                        color: #94a3b8;
                        line-height: 1.6;
                    }

                    a {
                        display: inline-block;
                        margin-top: 15px;
                        padding: 12px 22px;
                        background: #0284c7;
                        color: white;
                        text-decoration: none;
                        border-radius: 8px;
                    }
                </style>
            </head>

            <body>
                <div class="error-card">
                    <h2>Stock Not Found</h2>

                    <p>
                        The stock symbol "{{ symbol }}" could not
                        be found. Please check and try again.
                    </p>

                    <p>Examples: AAPL, MSFT, IBM</p>

                    <a href="/">Back to Dashboard</a>
                </div>
            </body>
            </html>
        """, symbol=symbol)

    except (ValueError, requests.RequestException) as error:

        print("API unavailable:", error)
        print("Loading sample data...")

        df = get_sample_data(symbol)

        data_source = "Sample Data (Demo Only)"

    latest = df.iloc[-1]

    if len(df) >= 2:

        previous = df.iloc[-2]

        price_change = (
            latest["Close"] - previous["Close"]
        )

        percentage_change = (
            price_change / previous["Close"]
        ) * 100

    else:
        price_change = 0
        percentage_change = 0

    stock = {
        "symbol": symbol,
        "date": df.index[-1].strftime("%Y-%m-%d"),
        "price": latest["Close"],
        "high": latest["High"],
        "low": latest["Low"],
        "volume": int(latest["Volume"]),
        "change": price_change,
        "percentage_change": percentage_change,
        "data_source": data_source
    }

    # Create interactive chart
    fig = px.line(
        df,
        x=df.index,
        y="Close",
        title=f"{symbol} Daily Closing Price",
        labels={
            "x": "Date",
            "Close": "Price (USD)"
        }
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#151f32",
        plot_bgcolor="#151f32",
        font=dict(color="#e2e8f0"),
        title_font=dict(color="#38bdf8"),
        hovermode="x unified"
    )

    chart = fig.to_html(
        full_html=False,
        include_plotlyjs="cdn",
        config={
            "responsive": True,
            "displayModeBar": True
        }
    )

    # Last 10 days historical data
    table_df = df.tail(10).sort_index(
        ascending=False
    )

    table = table_df.to_html(
        classes="stock-table",
        border=0,
        float_format=lambda value: f"{value:.2f}"
    )

    return render_template(
        "index.html",
        stock=stock,
        chart=chart,
        table=table
    )


if __name__ == "__main__":
    app.run(debug=False)
