from sklearn.ensemble import RandomForestRegressor


def train_rf(X_train, y_train):
    model = RandomForestRegressor(
        n_estimators=500,   # number of trees (stability)
        max_depth=10,       # depth of each tree (overfitting control)
        random_state=42     # reproducibility (a seed)
    )

    model.fit(X_train, y_train)
    return model


def forecast_rf(model, X_test):
    return model.predict(X_test)