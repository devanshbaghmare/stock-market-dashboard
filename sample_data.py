
import pandas as pd


def get_sample_data(symbol="AAPL"):

    dates = pd.date_range(
        end=pd.Timestamp.today().normalize(),
        periods=30,
        freq="B"
    )

    data = {
        "Open": [340 + i for i in range(30)],
        "High": [345 + i for i in range(30)],
        "Low": [338 + i for i in range(30)],
        "Close": [343 + i for i in range(30)],
        "Volume": [1000000 + (i * 10000) for i in range(30)]
    }

    df = pd.DataFrame(data, index=dates)

    return df
