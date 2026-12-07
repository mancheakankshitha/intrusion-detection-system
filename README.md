# Intrusion Detection System: ML Model + Django Web App

A machine learning system that classifies network traffic as **normal or anomaly (malicious)**, served through a Django web application with user registration, admin approval, a prediction page and prediction history.

## Project overview

| Part | Description |
|---|---|
| Model (notebook) | Network-traffic classifier trained on KDD-style intrusion features (`protocol_type`, `service`, `flag`, `src_bytes`, `dst_bytes`, connection and host rates, ...) |
| Feature selection | Random Forest feature importance, keeping the **top 15 features** |
| Classifier | Extra Trees classifier wrapped in a soft-voting ensemble (`VotingClassifier`) |
| Web app | Django app with login, registration (admin approval required), dashboard, live prediction with confidence score, and per-user history |

**Result:** the voting classifier reaches an **ROC-AUC of 0.9987** on the held-out test split (see `ultimate_ai/static/images/accuracy.png`).

## Features of the web app

- User registration with profile photo and bio; new accounts stay inactive until an admin approves them
- Login / logout and a user dashboard
- **Predict** page: enter connection features, get the predicted class and a confidence score
- **My predictions** page that stores every prediction per user
- Django admin panel for approving users

## Tech stack

Python, Pandas, NumPy, Scikit-learn, Joblib, Django, Django REST Framework (token auth), SQLite, HTML/CSS.

## Repository structure

```
intrusion-detection-system/
├── Intrusion_Detection_Model.ipynb   # data prep, feature selection, training, evaluation
├── requirements.txt
└── ultimate_ai/                      # Django project
    ├── manage.py
    ├── models/                       # trained model, selected features, label encoders
    ├── accounts/  dashboard/  app/   # Django apps
    ├── templates/  static/
    └── ultimate_ai/                  # project settings and urls
```

## Run locally (Windows)

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cd ultimate_ai
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

1. Register a new user on the **Register** page.
2. Log in to `/admin` with the superuser, open **Users**, and tick **Active** for the new user.
3. Log in as that user and open **Predict**.

## Notes

- The training dataset (`intrusion_dataset.txt`) is not included in this repository. The notebook was written for Google Colab and reads it from Google Drive, so change the file path to run it elsewhere.
- The trained model files in `ultimate_ai/models/` are included so the web app works without retraining.
- `DEBUG = True` and the development `SECRET_KEY` in `settings.py` are for local use only; change them before any real deployment.
