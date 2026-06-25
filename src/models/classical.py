"""
Classificador de presença com Random Forest / XGBoost.

Pipeline:
  features estatísticas + espectrais + temporais → scaler → classificador

Uso:
    clf = PresenceClassifier(model="random_forest")
    clf.fit(X_train, y_train)
    clf.evaluate(X_test, y_test)
    clf.save("src/models/saved/presence_rf.pkl")
    clf2 = PresenceClassifier.load("src/models/saved/presence_rf.pkl")
"""

import numpy as np
import joblib
from pathlib import Path
from typing import Literal, Optional
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, accuracy_score


class PresenceClassifier:

    MODELS = {
        "random_forest": RandomForestClassifier(
            n_estimators=200, max_depth=10, random_state=42, n_jobs=-1
        ),
        "gradient_boosting": GradientBoostingClassifier(
            n_estimators=100, learning_rate=0.1, max_depth=5, random_state=42
        ),
    }

    def __init__(self, model: Literal["random_forest", "gradient_boosting"] = "random_forest"):
        estimator = self.MODELS[model]
        self.pipeline = Pipeline([
            ("scaler", StandardScaler()),
            ("clf", estimator),
        ])
        self.classes_: Optional[np.ndarray] = None
        self._model_name = model

    def fit(self, X: np.ndarray, y: np.ndarray):
        """Treina o classificador."""
        self.pipeline.fit(X, y)
        self.classes_ = self.pipeline.classes_
        print(f"[PresenceClassifier] Treinado com {len(X)} amostras, classes: {self.classes_}")
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.pipeline.predict(X)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return self.pipeline.predict_proba(X)

    def evaluate(self, X_test: np.ndarray, y_test: np.ndarray) -> dict:
        y_pred = self.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        report = classification_report(y_test, y_pred, output_dict=True)
        print(f"\n[PresenceClassifier] Acurácia: {acc:.3f}")
        print(classification_report(y_test, y_pred))
        return {"accuracy": acc, "report": report}

    def feature_importance(self, feature_names: list) -> dict:
        """Retorna importância das features (só funciona com Random Forest / GB)."""
        clf = self.pipeline.named_steps["clf"]
        if hasattr(clf, "feature_importances_"):
            importance = clf.feature_importances_
            return dict(sorted(
                zip(feature_names, importance),
                key=lambda x: x[1], reverse=True
            ))
        return {}

    def save(self, path: str):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.pipeline, path)
        print(f"[PresenceClassifier] Modelo salvo em {path}")

    @classmethod
    def load(cls, path: str) -> "PresenceClassifier":
        obj = cls.__new__(cls)
        obj.pipeline = joblib.load(path)
        obj.classes_ = obj.pipeline.classes_
        print(f"[PresenceClassifier] Modelo carregado de {path}")
        return obj
