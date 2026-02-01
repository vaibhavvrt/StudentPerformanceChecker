# Training script placeholder (use requirements to install sklearn etc.)
import pandas as pd
from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix
import joblib

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "students.csv"
MODEL_PATH = ROOT / "model" / "student_rf_pipeline.pkl"

def load_data(path=DATA_PATH):
    df = pd.read_csv(path)
    df['extracurricular_sports'] = df['extracurricular_sports'].astype(int)
    return df

def features_and_target(df):
    X = df[[
        "attendance_pct",
        "study_time_hrs",
        "behavior_score",
        "midterm_marks",
        "assignment_marks",
        "extracurricular_sports"
    ]]
    y = df["pass_flag"].astype(int)
    return X, y

def train_and_save():
    df = load_data()
    X, y = features_and_target(df)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )

    pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("rf", RandomForestClassifier(
            n_estimators=200,
            random_state=42,
            class_weight='balanced',
            n_jobs=-1
        ))
    ])

    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(pipeline, X_train, y_train, cv=skf, scoring='accuracy')
    print("CV accuracy scores:", cv_scores)
    print("CV mean accuracy:", cv_scores.mean())

    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    print("Test classification report:")
    print(classification_report(y_test, y_pred))
    print("Confusion matrix:\n", classification_report(y_test, y_pred))

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    print("Saved model to", MODEL_PATH)

if __name__ == "__main__":
    train_and_save()
