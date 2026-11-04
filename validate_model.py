
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import TimeSeriesSplit

daily_df = pd.read_csv("data/processed/cleaned_online_retail.csv", parse_dates=["InvoiceDate"], low_memory=False)

daily_df["date"] = daily_df["InvoiceDate"].dt.date

calendar_df = daily_df.groupby("date")["Revenue"].sum().to_frame("daily_revenue")
calendar_df.index = pd.to_datetime(calendar_df.index)
calendar_df = calendar_df.asfreq("D", fill_value=0)

model_df = calendar_df.copy()
model_df["day_of_week"] = model_df.index.dayofweek
model_df["day_of_month"] = model_df.index.day
model_df["month"] = model_df.index.month
model_df["is_weekend"] = (model_df.index.dayofweek >= 5).astype(int)
model_df["lag_1"] = model_df["daily_revenue"].shift(1)
model_df["lag_7"] = model_df["daily_revenue"].shift(7)
model_df["rolling_mean_7"] = model_df["daily_revenue"].shift(1).rolling(7).mean()
model_df["rolling_mean_28"] = model_df["daily_revenue"].shift(1).rolling(28).mean()
model_df["revenue_momentum"] = model_df["rolling_mean_7"] / model_df["rolling_mean_28"]
model_df = model_df.dropna()

tscv = TimeSeriesSplit(n_splits=3)
validation_results = []

for fold, (train_idx, val_idx) in enumerate(tscv.split(model_df), 1):
    fold_train = model_df.iloc[train_idx]
    fold_val = model_df.iloc[val_idx]

    X_train = fold_train.drop(columns=["daily_revenue"])
    y_train = fold_train["daily_revenue"]
    X_val = fold_val.drop(columns=["daily_revenue"])
    y_val = fold_val["daily_revenue"]

    model = RandomForestRegressor(n_estimators=300, max_depth=8, min_samples_split=5, min_samples_leaf=2, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    predictions = model.predict(X_val)

    validation_results.append({
        "fold": fold,
        "MAE": mean_absolute_error(y_val, predictions),
        "RMSE": np.sqrt(mean_squared_error(y_val, predictions))
    })

print(pd.DataFrame(validation_results).round(2).to_string(index=False))


trend_results = []

for fold, (train_idx, val_idx) in enumerate(tscv.split(model_df), 1):
    fold_train = model_df.iloc[train_idx].copy()
    fold_val = model_df.iloc[val_idx].copy()

    fold_train["time_index"] = np.arange(len(fold_train))
    fold_val["time_index"] = np.arange(len(fold_train), len(fold_train) + len(fold_val))

    X_train = fold_train.drop(columns=["daily_revenue"])
    y_train = fold_train["daily_revenue"]
    X_val = fold_val.drop(columns=["daily_revenue"])
    y_val = fold_val["daily_revenue"]

    model = RandomForestRegressor(n_estimators=300, max_depth=8, min_samples_split=5, min_samples_leaf=2, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    predictions = model.predict(X_val)

    trend_results.append({
        "fold": fold,
        "MAE": mean_absolute_error(y_val, predictions),
        "RMSE": np.sqrt(mean_squared_error(y_val, predictions))
    })

print("\nTrend model results:")
print(pd.DataFrame(trend_results).round(2).to_string(index=False))

seasonal_results = []

for fold, (train_idx, val_idx) in enumerate(tscv.split(model_df), 1):
    fold_val = model_df.iloc[val_idx]
    actual = fold_val["daily_revenue"]
    predictions = fold_val["lag_7"]

    seasonal_results.append({
        "fold": fold,
        "MAE": mean_absolute_error(actual, predictions),
        "RMSE": np.sqrt(mean_squared_error(actual, predictions))
    })

print("\nSeasonal naive results:")
print(pd.DataFrame(seasonal_results).round(2).to_string(index=False))

for fold, (train_idx, val_idx) in enumerate(tscv.split(model_df), 1):
    fold_train = model_df.iloc[train_idx]
    fold_val = model_df.iloc[val_idx]

    print(f"\nFold {fold}")
    print("Training:", fold_train.index.min().date(), "to", fold_train.index.max().date())
    print("Validation:", fold_val.index.min().date(), "to", fold_val.index.max().date())
    print("Training mean revenue:", round(fold_train["daily_revenue"].mean(), 2))
    print("Validation mean revenue:", round(fold_val["daily_revenue"].mean(), 2))

monthly_revenue = calendar_df["daily_revenue"].resample("ME").sum().to_frame("revenue")
monthly_revenue["previous_month"] = monthly_revenue["revenue"].shift(1)
monthly_revenue["growth_pct"] = ((monthly_revenue["revenue"] - monthly_revenue["previous_month"]) / monthly_revenue["previous_month"]) * 100

print(monthly_revenue.round(2).to_string())