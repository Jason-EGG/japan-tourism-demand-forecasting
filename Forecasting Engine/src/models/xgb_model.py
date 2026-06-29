from xgboost import XGBRegressor


def train_xgb(X_train, y_train):
    model = XGBRegressor(
        n_estimators=500,
        learning_rate=0.05,
        max_depth=6,
        subsample=0.8,          # each tree sees 80% of the data (randomness and reduces overfitting)
        colsample_bytree=0.8,   # each tree sees 80% of the features
        random_state=42
    )

    model.fit(X_train, y_train)

    return model


def forecast_xgb(model, X_test):
    return model.predict(X_test)