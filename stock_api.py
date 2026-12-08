
import os
import re
import requests
import pandas as pd

from datetime import datetime, timedelta


# Custom error for invalid stock symbols
class InvalidSymbolError(ValueError):
    pass


# Get API key from environment variable
def get_api_key():

    api_key = os.getenv("ALPHA_VANTAGE_API_KEY")

    if not api_key:
        raise ValueError("API key not found!")

    return api_key


# Load cached stock data
def load_cache(cache_file):

    return pd.read_csv(
        cache_file,
        index_col=0,
        parse_dates=True
    )


# Fetch latest stock information
def get_stock_data():

    api_key = get_api_key()

    url = "https://www.alphavantage.co/query"

    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": "AAPL",
        "apikey": api_key
    }

    response = requests.get(
        url,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    if "Time Series (Daily)" not in data:
        raise ValueError(
            data.get("Note")
            or data.get("Information")
            or data.get("Error Message")
            or "Stock data unavailable"
        )

    stock_data = data["Time Series (Daily)"]

    latest_date = list(stock_data.keys())[0]
    latest_price = stock_data[latest_date]

    return {
        "symbol": "AAPL",
        "date": latest_date,
        "price": float(latest_price["4. close"]),
        "high": float(latest_price["2. high"]),
        "low": float(latest_price["3. low"]),
        "volume": int(latest_price["5. volume"])
    }


# Fetch historical stock data with caching
def get_historical_data(symbol="AAPL"):

    symbol = symbol.strip().upper()

    # Validate stock symbol format
    if not re.fullmatch(r"[A-Z0-9.-]{1,20}", symbol):
        raise InvalidSymbolError(
            "Invalid stock symbol format."
        )

    # Create cache folder
    os.makedirs("cache", exist_ok=True)

    cache_file = os.path.join(
        "cache",
        f"{symbol}.csv"
    )

    # Check existing cache
    if os.path.exists(cache_file):

        file_time = datetime.fromtimestamp(
            os.path.getmtime(cache_file)
        )

        cache_age = datetime.now() - file_time

        # Use cache if less than 24 hours old
        if cache_age < timedelta(hours=24):

            print(f"Using cached data for {symbol}")

            return load_cache(cache_file)

    # Get API key only when fresh data is required
    api_key = get_api_key()

    url = "https://www.alphavantage.co/query"

    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": symbol,
        "outputsize": "compact",
        "apikey": api_key
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

    except requests.RequestException:

        # Use old cache if network request fails
        if os.path.exists(cache_file):

            print(f"Network unavailable. Using old cache for {symbol}")

            return load_cache(cache_file)

        raise

    # Check API response
    if "Time Series (Daily)" not in data:

        error_message = data.get("Error Message")

        # Invalid symbol
        if error_message:

            raise InvalidSymbolError(
                "Stock symbol not found. Please check and try again."
            )

        message = (
            data.get("Note")
            or data.get("Information")
            or "Historical stock data unavailable."
        )

        # Use old cache if API limit is reached
        if os.path.exists(cache_file):

            print(f"API unavailable. Using old cache for {symbol}")

            return load_cache(cache_file)

        raise ValueError(message)

    # Convert API data into DataFrame
    df = pd.DataFrame.from_dict(
        data["Time Series (Daily)"],
        orient="index"
    )

    # Rename columns
    df = df.rename(columns={
        "1. open": "Open",
        "2. high": "High",
        "3. low": "Low",
        "4. close": "Close",
        "5. volume": "Volume"
    })

    # Convert values into numeric format
    df = df.astype(float)

    # Convert index into dates
    df.index = pd.to_datetime(df.index)

    # Sort dates from oldest to newest
    df = df.sort_index()

    # Save data in cache
    df.to_csv(cache_file)

    print(f"Fresh data saved for {symbol}")

    return df
