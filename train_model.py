
import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit

daily_df = pd.read_csv(
    "data/processed/cleaned_online_retail.csv",
    parse_dates=["InvoiceDate"],
    low_memory=False
)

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
model_df = model_df.dropna()

X = model_df.drop(columns=["daily_revenue"])
y = model_df["daily_revenue"]

tscv = TimeSeriesSplit(n_splits=3)

model = RandomForestRegressor(
    min_samples_split=5,
    random_state=42,
    n_jobs=-1
)

param_grid = {
    "n_estimators": [200, 300],
    "max_depth": [6, 8],
    "min_samples_leaf": [1, 2]
}

grid_search = GridSearchCV(
    estimator=model,
    param_grid=param_grid,
    cv=tscv,
    scoring="neg_mean_absolute_error",
    n_jobs=-1,
    verbose=1
)

grid_search.fit(X, y)

best_model = grid_search.best_estimator_

os.makedirs("models", exist_ok=True)

model_artifact = {
    "model": best_model,
    "features": list(X.columns),
    "best_params": grid_search.best_params_,
    "cv_mae": -grid_search.best_score_
}

model_path = "models/revenue_forecaster.joblib"
joblib.dump(model_artifact, model_path)

loaded_artifact = joblib.load(model_path)
loaded_model = loaded_artifact["model"]

sample_prediction = loaded_model.predict(X.iloc[[-1]])

print("\nGrid Search Results")
print("Best Parameters:", grid_search.best_params_)
print("Best Cross-Validation MAE:", round(-grid_search.best_score_, 2))
print("Training Records:", len(X))
print("Features:", list(X.columns))

print("\nModel Save Verification")
print("Saved File:", model_path)
print("Reload Successful:", isinstance(loaded_model, RandomForestRegressor))
print("Sample Prediction:", round(sample_prediction[0], 2))
