from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import pandas as pd
from pydantic import BaseModel
from io import BytesIO
import os

from amla.pipeline import AMLAPipeline
from amla import utils


def load_config_file(path='config.env'):
    if not os.path.exists(path):
        return

    with open(path) as config:
        for line in config:
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            key, value = line.split('=', 1)
            os.environ.setdefault(key.strip(), value.strip())


def parse_cors_origins(value):
    origins = [origin.strip() for origin in value.split(',') if origin.strip()]
    return origins or ['http://localhost:8501', 'http://127.0.0.1:8501']


load_config_file()

API_HOST = os.getenv('API_HOST', '0.0.0.0')
API_PORT = int(os.getenv('API_PORT', '8000'))
CORS_ORIGINS = parse_cors_origins(os.getenv('CORS_ORIGINS', 'http://localhost:8501,http://127.0.0.1:8501'))
MAX_UPLOAD_MB = float(os.getenv('MAX_UPLOAD_MB', '25'))
MAX_UPLOAD_BYTES = int(MAX_UPLOAD_MB * 1024 * 1024)

app = FastAPI(
    title="AMLA API",
    description="Adaptive Meta-Learning Architecture for Dataset Characterization and Algorithm Selection",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline = AMLAPipeline()


class FeedbackRequest(BaseModel):
    dataset_hash: str
    algorithm: str
    f1_score: float


async def read_uploaded_csv(file: UploadFile):
    if not file.filename or not file.filename.lower().endswith('.csv'):
        raise HTTPException(status_code=400, detail='Only CSV files are supported.')

    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail='Uploaded CSV is empty.')
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f'CSV upload exceeds the {MAX_UPLOAD_MB:g} MB limit.'
        )

    try:
        return pd.read_csv(BytesIO(contents))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f'Failed to parse CSV: {exc}') from exc


@app.get("/")
def root():
    return {
        "message": "AMLA API - Adaptive Meta-Learning Architecture",
        "version": "1.0.0",
        "endpoints": [
            "/analyze",
            "/benchmark",
            "/feedback",
            "/stats",
            "/retrain",
            "/health"
        ]
    }


@app.get("/health")
def health_check():
    stats = pipeline.get_system_stats()
    return {
        "status": "healthy",
        "total_experiments": stats['total_experiments'],
        "model_loaded": stats['model_loaded'],
        "cors_origins": CORS_ORIGINS,
        "max_upload_mb": MAX_UPLOAD_MB
    }


@app.post("/analyze")
async def analyze_dataset(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    dataset_name: str = Form(default="Unknown"),
    domain: str = Form(default="general")
):
    try:
        df = await read_uploaded_csv(file)
        
        valid, issues = utils.validate_dataset(df, target_column)
        if not valid:
            return JSONResponse(
                status_code=400,
                content={"error": "Invalid dataset", "issues": issues}
            )
        
        result = pipeline.run(
            df=df,
            target_col=target_column,
            dataset_name=dataset_name,
            domain=domain,
            return_details=True
        )

        if result['status'] == 'success':
            explanation = utils.generate_explanation(
                result['meta_features'],
                result['algorithm_recommendation']['recommended_algorithm'],
                result['algorithm_recommendation'].get('similar_datasets', [])
            )
            result['explanation'] = explanation
            result['confidence_label'] = utils.format_confidence(
                result['algorithm_recommendation']['confidence']
            )
        
        return result
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"error": e.detail}
        )
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


@app.post("/benchmark")
async def benchmark_algorithms(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    cv_folds: int = Form(default=5)
):
    try:
        if cv_folds < 2 or cv_folds > 10:
            return JSONResponse(
                status_code=400,
                content={"error": "cv_folds must be between 2 and 10"}
            )

        df = await read_uploaded_csv(file)

        valid, issues = utils.validate_dataset(df, target_column)
        if not valid:
            return JSONResponse(
                status_code=400,
                content={"error": "Invalid dataset", "issues": issues}
            )
        
        results = pipeline.run_benchmark_algorithms(
            df=df,
            target_col=target_column,
            cv_folds=cv_folds
        )

        return results
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"error": e.detail}
        )
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


@app.post("/feedback")
def submit_feedback(request: FeedbackRequest):
    result = pipeline.add_feedback(
        df=None,
        target_col=None,
        actual_algorithm=request.algorithm,
        actual_f1_score=request.f1_score
    )
    
    return result


@app.get("/stats")
def get_stats():
    stats = pipeline.get_system_stats()
    return stats


@app.post("/retrain")
def retrain_model():
    result = pipeline.retrain()
    return result


@app.get("/meta-features")
def get_meta_features_info():
    return {
        "layers": {
            "layer_1": {
                "name": "Simple Statistical Features",
                "features": [
                    "l1_n_instances - Number of rows",
                    "l1_n_features - Number of columns",
                    "l1_missing_pct - Percentage of missing values",
                    "l1_n_classes - Number of target classes",
                    "l1_imbalance_ratio - Class imbalance ratio",
                    "l1_n_numerical - Number of numerical features",
                    "l1_n_categorical - Number of categorical features"
                ]
            },
            "layer_2": {
                "name": "Distribution Features",
                "features": [
                    "l2_mean_skewness - Average skewness",
                    "l2_mean_kurtosis - Average kurtosis",
                    "l2_mean_variance - Mean feature variance",
                    "l2_mean_correlation - Mean feature correlation",
                    "l2_outlier_ratio - Proportion of outliers"
                ]
            },
            "layer_3": {
                "name": "Information-Theoretic Features",
                "features": [
                    "l3_mean_mutual_info - Average MI with target",
                    "l3_max_mutual_info - Maximum MI with target",
                    "l3_redundancy_score - Feature redundancy",
                    "l3_class_entropy - Target entropy"
                ]
            },
            "layer_4": {
                "name": "Landmarker Features",
                "features": [
                    "l4_landmark_dt - Decision Stump accuracy",
                    "l4_landmark_nb - Naive Bayes accuracy",
                    "l4_landmark_knn - 1-NN accuracy",
                    "l4_landmark_svm - Linear SVM accuracy"
                ]
            }
        },
        "total_features": 21
    }


@app.get("/algorithms")
def get_algorithm_pool():
    return {
        "algorithms": [
            {
                "name": "RandomForest",
                "description": "Ensemble of decision trees with random feature selection",
                "type": "ensemble"
            },
            {
                "name": "GradientBoosting",
                "description": "Sequential ensemble using gradient descent",
                "type": "ensemble"
            },
            {
                "name": "LogisticRegression",
                "description": "Linear model with logistic sigmoid function",
                "type": "linear"
            },
            {
                "name": "SVM",
                "description": "Maximum margin classifier with RBF kernel",
                "type": "kernel"
            },
            {
                "name": "KNN",
                "description": "Instance-based learning with k=5",
                "type": "instance-based"
            }
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=API_HOST, port=API_PORT)
