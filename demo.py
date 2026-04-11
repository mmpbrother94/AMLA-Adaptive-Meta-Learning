import pandas as pd
import numpy as np
from sklearn.datasets import make_classification
import tempfile
import os

from amla.characterizer import DatasetCharacterizer
from amla.feature_advisor import FeatureAugmentationAdvisor
from amla.pipeline import AMLAPipeline


def create_test_dataset():
    X, y = make_classification(
        n_samples=500,
        n_features=15,
        n_informative=8,
        n_redundant=4,
        n_classes=2,
        random_state=42
    )
    
    df = pd.DataFrame(X, columns=[f'feature_{i}' for i in range(15)])
    df['target'] = y
    
    df.loc[::20, 'feature_0'] = np.nan
    
    df = df.fillna(df.median())
    
    return df


def demo_analysis():
    print("="*60)
    print("AMLA DEMONSTRATION")
    print("="*60)
    
    print("\n1. Creating test dataset...")
    df = create_test_dataset()
    print(f"   Dataset shape: {df.shape}")
    print(f"   Target distribution: {df['target'].value_counts().to_dict()}")
    
    print("\n2. Initializing AMLA Pipeline...")
    pipeline = AMLAPipeline()
    
    print("\n3. Running analysis...")
    try:
        result = pipeline.run(
            df=df,
            target_col='target',
            dataset_name='Demo Dataset',
            domain='general',
            return_details=True
        )
    except Exception as e:
        import traceback
        print(f"\n[ERROR in analysis]: {e}")
        traceback.print_exc()
        return
    
    if result['status'] == 'success':
        print("\n" + "-"*60)
        print("ANALYSIS RESULTS")
        print("-"*60)
        
        rec = result['algorithm_recommendation']
        print(f"\nRecommended Algorithm: {rec['recommended_algorithm']}")
        print(f"Confidence: {rec['confidence']:.1%}")
        print(f"Method: {rec['method']}")
        
        print("\nRanked Algorithms:")
        for i, algo in enumerate(rec['ranked_algorithms'][:5], 1):
            print(f"   {i}. {algo['algorithm']}: {algo['combined_score']:.4f}")
        
        print("\n" + "-"*60)
        print("FEATURE HEALTH REPORT")
        print("-"*60)
        
        health = result['feature_analysis']['health_summary']
        print(f"Status: {health['status'].upper()}")
        print(f"Total Issues: {health['total_issues']}")
        print(f"  - High Severity: {health['high_severity']}")
        print(f"  - Medium Severity: {health['medium_severity']}")
        print(f"  - Low Severity: {health['low_severity']}")
        
        recommendations = result['feature_analysis']['recommendations']
        if recommendations:
            print("\nTop Recommendations:")
            for rec in recommendations[:3]:
                print(f"   [{rec['severity'].upper()}] {rec['action']}")
        
        print("\n" + "-"*60)
        print("META-FEATURES (Dataset DNA)")
        print("-"*60)
        
        meta = result['meta_features']
        print(f"Dataset Hash: {meta['dataset_hash']}")
        print(f"Instances: {int(meta['l1_n_instances'])}")
        print(f"Features: {int(meta['l1_n_features'])}")
        print(f"Classes: {int(meta['l1_n_classes'])}")
        print(f"Landmark DT: {float(meta['l4_landmark_dt']):.4f}")
        print(f"Landmark NB: {float(meta['l4_landmark_nb']):.4f}")
        
        print("\n" + "="*60)
        print("DEMO COMPLETE")
        print("="*60)
        
    else:
        print(f"\nError: {result.get('error', 'Unknown error')}")


def demo_benchmark():
    print("\n" + "="*60)
    print("ALGORITHM BENCHMARKING")
    print("="*60)
    
    df = create_test_dataset()
    pipeline = AMLAPipeline()
    
    print("\nRunning benchmark (this may take a minute)...")
    results = pipeline.run_benchmark_algorithms(df, 'target', cv_folds=3)
    
    print("\nResults:")
    for algo in ['RandomForest', 'GradientBoosting', 'LogisticRegression', 'SVM', 'KNN']:
        if algo in results:
            r = results[algo]
            print(f"   {algo}: F1={r['f1']:.4f}, Acc={r['accuracy']:.4f}")
    
    if 'best_algorithm' in results:
        print(f"\nBest: {results['best_algorithm']} (F1={results['winning_score']:.4f})")


if __name__ == "__main__":
    demo_analysis()
    demo_benchmark()
