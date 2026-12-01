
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

base_model_df = calendar_df.copy()
base_model_df["day_of_week"] = base_model_df.index.dayofweek
base_model_df["day_of_month"] = base_model_df.index.day
base_model_df["month"] = base_model_df.index.month
base_model_df["is_weekend"] = (base_model_df.index.dayofweek >= 5).astype(int)
base_model_df["lag_1"] = base_model_df["daily_revenue"].shift(1)
base_model_df["lag_7"] = base_model_df["daily_revenue"].shift(7)
base_model_df["rolling_mean_7"] = base_model_df["daily_revenue"].shift(1).rolling(7).mean()

model_df = base_model_df.copy()
model_df["rolling_mean_28"] = model_df["daily_revenue"].shift(1).rolling(28).mean()
model_df["revenue_momentum"] = model_df["rolling_mean_7"] / model_df["rolling_mean_28"]
model_df = model_df.dropna()

base_model_df = base_model_df.loc[model_df.index]

tscv = TimeSeriesSplit(n_splits=3)
comparison_results = []
error_analysis = []

for fold, (train_idx, val_idx) in enumerate(tscv.split(model_df), 1):
    base_train = base_model_df.iloc[train_idx]
    base_val = base_model_df.iloc[val_idx]

    expanded_train = model_df.iloc[train_idx]
    expanded_val = model_df.iloc[val_idx]

    y_train = base_train["daily_revenue"]
    y_val = base_val["daily_revenue"]

    base_model = RandomForestRegressor(n_estimators=300, max_depth=8, min_samples_split=5, min_samples_leaf=2, random_state=42, n_jobs=-1)
    base_model.fit(base_train.drop(columns=["daily_revenue"]), y_train)
    base_predictions = base_model.predict(base_val.drop(columns=["daily_revenue"]))

    expanded_model = RandomForestRegressor(n_estimators=300, max_depth=8, min_samples_split=5, min_samples_leaf=2, random_state=42, n_jobs=-1)
    expanded_model.fit(expanded_train.drop(columns=["daily_revenue"]), y_train)
    expanded_predictions = expanded_model.predict(expanded_val.drop(columns=["daily_revenue"]))

    seasonal_predictions = base_val["lag_7"]

    for date, actual, predicted in zip(base_val.index, y_val, base_predictions):
        error_analysis.append({
            "date": date,
            "actual": actual,
            "predicted": predicted,
            "error": actual - predicted,
            "absolute_error": abs(actual - predicted),
            "day": date.day_name()
        })

    for name, predictions in [
        ("Baseline RF", base_predictions),
        ("Expanded RF", expanded_predictions),
        ("Seasonal Naive", seasonal_predictions)
    ]:
        comparison_results.append({
            "Fold": fold,
            "Model": name,
            "MAE": mean_absolute_error(y_val, predictions),
            "RMSE": np.sqrt(mean_squared_error(y_val, predictions)),
            "WAPE": np.abs(y_val - predictions).sum() / np.abs(y_val).sum() * 100
        })

results_df = pd.DataFrame(comparison_results)

print("\nControlled model comparison:")
print(results_df.round(2).to_string(index=False))

print("\nAverage performance across folds:")
print(results_df.groupby("Model")[["MAE", "RMSE", "WAPE"]].mean().round(2).to_string())

errors_df = pd.DataFrame(error_analysis)

print("\n10 largest baseline prediction errors:")
print(errors_df.nlargest(10, "absolute_error").round(2).to_string(index=False))

print("\nAverage prediction bias:", round(errors_df["error"].mean(), 2))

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

print("\nMonthly revenue analysis:")
print(monthly_revenue.round(2).to_string())
