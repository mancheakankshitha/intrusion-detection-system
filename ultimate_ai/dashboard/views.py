from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from app.models import Prediction
from app.utils import run_prediction

@login_required
def dashboard_view(request):
    total = Prediction.objects.filter(user=request.user).count()
    return render(request, 'dashboard/dashboard.html', {'total': total})

@login_required
def predict_view1(request):
    if request.method == "POST":
        values = request.POST['data'].split(',')
        result = run_prediction(values)

        Prediction.objects.create(
            user=request.user,
            input_data=str(values),
            result=str(result)
        )

        return render(request, 'predict.html', {'result': result})

    return render(request, 'predict.html')

@login_required
def history_view(request):
    predictions = Prediction.objects.filter(user=request.user)
    return render(request, 'history.html', {'predictions': predictions})



from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from app.models import Prediction
import pandas as pd
import joblib

# 🔹 Load once (outside function)
model = joblib.load("models/voting_model.pkl")
features = joblib.load("models/features.pkl")
encoders = joblib.load("models/encoders.pkl")


@login_required
def predict_view(request):
    result = None
    confidence = None

    if request.method == "POST":
        try:
            # 🔹 Collect input properly (FIXED)
            data = {
                'duration': float(request.POST.get('duration', 0)),
                'protocol_type': request.POST.get('protocol_type', ''),
                'service': request.POST.get('service', ''),
                'flag': request.POST.get('flag', ''),
                'src_bytes': float(request.POST.get('src_bytes', 0)),
                'dst_bytes': float(request.POST.get('dst_bytes', 0)),
                'count': float(request.POST.get('count', 0)),
                'srv_count': float(request.POST.get('srv_count', 0)),
                'serror_rate': float(request.POST.get('serror_rate', 0)),
                'srv_serror_rate': float(request.POST.get('srv_serror_rate', 0)),
                'same_srv_rate': float(request.POST.get('same_srv_rate', 0)),
                'dst_host_count': float(request.POST.get('dst_host_count', 0)),
                'dst_host_srv_count': float(request.POST.get('dst_host_srv_count', 0)),
                'dst_host_same_srv_rate': float(request.POST.get('dst_host_same_srv_rate', 0)),
                'dst_host_serror_rate': float(request.POST.get('dst_host_serror_rate', 0))
            }

            # 🔹 Convert to DataFrame
            input_df = pd.DataFrame([data])

            # 🔥 Encode categorical safely
            for col in ['protocol_type', 'service', 'flag']:
                if col in input_df.columns:
                    val = input_df[col].iloc[0]
                    if val in encoders[col].classes_:
                        input_df[col] = encoders[col].transform(input_df[col])
                    else:
                        input_df[col] = 0  # fallback

            # 🔥 Ensure all features exist (VERY IMPORTANT)
            for col in features:
                if col not in input_df.columns:
                    input_df[col] = 0

            # 🔹 Arrange feature order
            input_df = input_df[features]

            # 🔹 Predict
            prediction = model.predict(input_df)
            result = encoders['label'].inverse_transform(prediction)[0]

            # 🔥 Confidence score
            if hasattr(model, "predict_proba"):
                confidence = round(model.predict_proba(input_df).max() * 100, 2)

            # 🔹 Save to DB
            Prediction.objects.create(
                user=request.user,
                input_data=str(data),
                result=result
            )

        except Exception as e:
            result = f"Error: {str(e)}"

    return render(request, 'dashboard/predict.html', {
        'result': result,
        'confidence': confidence
    })
@login_required
def history_view(request):
    return render(request, 'dashboard/history.html')
@login_required
def my_predictions(request):
    predictions = Prediction.objects.filter(user=request.user)
    return render(request, 'dashboard/my_predictions.html', {'predictions': predictions})
@login_required
def profile_page(request):
    profile = request.user.profile
    return render(request, 'dashboard/profile.html', {
        'profile': profile
    })
