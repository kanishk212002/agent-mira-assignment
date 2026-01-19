"""
Complete training pipeline script
Runs the full ML pipeline from data loading to model training and evaluation
"""
import sys
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
import logging
import warnings
warnings.filterwarnings('ignore')

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from src import config
from src.data.loader import DataLoader
from src.data.preprocessor import HousePricePreprocessor
from src.models.train import ModelTrainer
from src.models.evaluate import ModelEvaluator

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main training pipeline"""
    
    print("\n" + "=" * 70)
    print("HOUSE PRICE PREDICTION - TRAINING PIPELINE")
    print("=" * 70 + "\n")
    
    # ======================== STEP 1: LOAD DATA ========================
    logger.info("STEP 1: Loading data...")
    
    # You need to specify your data file path here
    data_file = config.RAW_DATA_DIR / "Case Study 1 Data.xlsx"
    
    if not data_file.exists():
        logger.error(f"Data file not found: {data_file}")
        logger.info("Please place your data file in: house-price-prediction/data/raw/")
        logger.info("Expected file: Case Study 1 Data.xlsx")
        return
    
    loader = DataLoader()
    df = loader.load_data(data_file)
    
    # Print data summary
    loader.print_summary()
    
    # Validate data
    required_columns = [config.TARGET_COLUMN] + config.ALL_FEATURES
    is_valid, issues = loader.validate_data(required_columns)
    
    if not is_valid:
        logger.warning("Data validation issues found:")
        for issue in issues:
            logger.warning(f"  - {issue}")
    
    # ======================== STEP 2: PREPROCESSING ========================
    logger.info("\nSTEP 2: Preprocessing data...")
    
    preprocessor = HousePricePreprocessor(config)
    X_processed, y = preprocessor.fit_transform(df)
    
    logger.info(f"Processed features shape: {X_processed.shape}")
    logger.info(f"Target shape: {y.shape}")
    logger.info(f"Features: {X_processed.columns.tolist()}")
    
    # ======================== STEP 3: TRAIN-TEST SPLIT ========================
    logger.info("\nSTEP 3: Splitting data...")
    
    X_train, X_test, y_train, y_test = train_test_split(
        X_processed, y,
        test_size=config.TEST_SIZE,
        random_state=config.RANDOM_STATE
    )
    
    # Further split training data for validation
    X_train, X_val, y_train, y_val = train_test_split(
        X_train, y_train,
        test_size=config.VALIDATION_SIZE,
        random_state=config.RANDOM_STATE
    )
    
    logger.info(f"Training set: {X_train.shape[0]} samples")
    logger.info(f"Validation set: {X_val.shape[0]} samples")
    logger.info(f"Test set: {X_test.shape[0]} samples")
    
    # Save splits
    train_data = pd.concat([X_train, y_train], axis=1)
    val_data = pd.concat([X_val, y_val], axis=1)
    test_data = pd.concat([X_test, y_test], axis=1)
    
    train_data.to_csv(config.SPLITS_DATA_DIR / "train.csv", index=False)
    val_data.to_csv(config.SPLITS_DATA_DIR / "validation.csv", index=False)
    test_data.to_csv(config.SPLITS_DATA_DIR / "test.csv", index=False)
    logger.info("✓ Data splits saved")
    
    # ======================== STEP 4: MODEL TRAINING ========================
    logger.info("\nSTEP 4: Training models...")
    
    trainer = ModelTrainer(config)
    
    # Train all models (with optional hyperparameter tuning)
    training_results = trainer.train_all_models(
        X_train, y_train,
        X_val, y_val,
        tune=config.PERFORM_TUNING
    )
    
    # ======================== STEP 5: MODEL EVALUATION ========================
    logger.info("\nSTEP 5: Evaluating models...")
    
    evaluator = ModelEvaluator(config)
    
    # Evaluate all models on test set
    evaluation_results = evaluator.evaluate_all_models(
        trainer.models, X_test, y_test
    )
    
    # Create comparison table
    comparison_df = evaluator.create_comparison_table(evaluation_results)
    
    # ======================== STEP 6: SELECT BEST MODEL ========================
    logger.info("\nSTEP 6: Selecting best model...")
    
    best_model_name, best_model = trainer.select_best_model(evaluation_results)
    
    # Get feature importance for best model
    feature_importance = trainer.get_feature_importance(best_model_name, top_n=20)
    
    # ======================== STEP 7: GENERATE DETAILED REPORT ========================
    logger.info("\nSTEP 7: Generating evaluation report...")
    
    # Get feature importance for all models
    feature_importance_dict = {}
    for model_name in trainer.models.keys():
        fi = trainer.get_feature_importance(model_name, top_n=15)
        if fi is not None:
            feature_importance_dict[model_name] = fi
    
    # Generate comprehensive report with visualizations
    report = evaluator.generate_report(
        trainer.models, X_test, y_test,
        feature_importance_dict
    )
    
    # ======================== STEP 8: SAVE MODELS AND ARTIFACTS ========================
    logger.info("\nSTEP 8: Saving models and artifacts...")
    
    # Save best model
    trainer.save_best_model()
    
    # Save preprocessor
    preprocessor_path = config.get_model_path(config.PREPROCESSOR_FILENAME)
    preprocessor.save(preprocessor_path)
    
    # Save evaluation results
    evaluator.save_results(config.get_model_path("evaluation_results.json"))
    
    # Save comparison table
    comparison_df.to_csv(config.get_model_path("model_comparison.csv"))
    
    # Save feature importance
    if feature_importance is not None:
        feature_importance.to_csv(
            config.get_model_path("feature_importance.csv"),
            index=False
        )
    
    logger.info("✓ All artifacts saved")
    
    # ======================== FINAL SUMMARY ========================
    print("\n" + "=" * 70)
    print("TRAINING PIPELINE COMPLETE!")
    print("=" * 70)
    print(f"\n✓ Best Model: {best_model_name}")
    print(f"✓ Test RMSE: {evaluation_results[best_model_name]['rmse']:,.2f}")
    print(f"✓ Test MAE: {evaluation_results[best_model_name]['mae']:,.2f}")
    print(f"✓ Test R² Score: {evaluation_results[best_model_name]['r2']:.4f}")
    print(f"✓ Test MAPE: {evaluation_results[best_model_name]['mape']:.2f}%")
    
    print(f"\nModel saved to: {config.get_model_path(config.MODEL_FILENAME)}")
    print(f"Preprocessor saved to: {config.get_model_path(config.PREPROCESSOR_FILENAME)}")
    print(f"Metadata saved to: {config.get_model_path(config.METADATA_FILENAME)}")
    
    print("\n" + "=" * 70)
    print("You can now run the API using:")
    print("  cd house-price-prediction")
    print("  uvicorn src.api.app:app --reload")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}", exc_info=True)
        sys.exit(1)
