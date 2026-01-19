"""
Model evaluation module
Provides comprehensive metrics and visualizations for model performance
"""
import pandas as pd
import numpy as np
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import logging
from typing import Dict, List, Tuple
import json

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelEvaluator:
    """
    Comprehensive model evaluation class
    Calculates metrics and creates visualizations
    """
    
    def __init__(self, config):
        """
        Initialize ModelEvaluator
        
        Args:
            config: Configuration module with all settings
        """
        self.config = config
        self.evaluation_results = {}
    
    def calculate_metrics(self, y_true: pd.Series, y_pred: np.ndarray, 
                         model_name: str = "model") -> Dict:
        """
        Calculate regression metrics
        
        Args:
            y_true: True target values
            y_pred: Predicted target values
            model_name: Name of the model
        
        Returns:
            Dictionary with all metrics
        """
        logger.info(f"Calculating metrics for {model_name}...")
        
        # Basic metrics
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        mae = mean_absolute_error(y_true, y_pred)
        r2 = r2_score(y_true, y_pred)
        
        # MAPE (Mean Absolute Percentage Error)
        mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
        
        # Additional metrics
        mse = mean_squared_error(y_true, y_pred)
        residuals = y_true - y_pred
        
        metrics = {
            'model_name': model_name,
            'rmse': float(rmse),
            'mae': float(mae),
            'r2': float(r2),
            'mape': float(mape),
            'mse': float(mse),
            'residuals_mean': float(residuals.mean()),
            'residuals_std': float(residuals.std())
        }
        
        # Log metrics
        logger.info(f"  RMSE: {rmse:,.2f}")
        logger.info(f"  MAE: {mae:,.2f}")
        logger.info(f"  R² Score: {r2:.4f}")
        logger.info(f"  MAPE: {mape:.2f}%")
        
        self.evaluation_results[model_name] = metrics
        
        return metrics
    
    def evaluate_model(self, model, X_test: pd.DataFrame, y_test: pd.Series,
                      model_name: str = "model") -> Dict:
        """
        Evaluate a model on test data
        
        Args:
            model: Trained model
            X_test: Test features
            y_test: Test target
            model_name: Name of the model
        
        Returns:
            Dictionary with evaluation metrics
        """
        logger.info(f"Evaluating {model_name} on test set...")
        
        # Make predictions
        y_pred = model.predict(X_test)
        
        # Calculate metrics
        metrics = self.calculate_metrics(y_test, y_pred, model_name)
        
        return metrics
    
    def evaluate_all_models(self, models: Dict, X_test: pd.DataFrame, 
                           y_test: pd.Series) -> Dict[str, Dict]:
        """
        Evaluate all models
        
        Args:
            models: Dictionary of trained models
            X_test: Test features
            y_test: Test target
        
        Returns:
            Dictionary with metrics for all models
        """
        logger.info("=" * 60)
        logger.info("EVALUATING ALL MODELS")
        logger.info("=" * 60)
        
        all_metrics = {}
        
        for model_name, model in models.items():
            logger.info(f"\n--- {model_name.upper()} ---")
            metrics = self.evaluate_model(model, X_test, y_test, model_name)
            all_metrics[model_name] = metrics
        
        logger.info("\n" + "=" * 60)
        logger.info("EVALUATION COMPLETE")
        logger.info("=" * 60)
        
        return all_metrics
    
    def create_comparison_table(self, all_metrics: Dict[str, Dict]) -> pd.DataFrame:
        """
        Create a comparison table for all models
        
        Args:
            all_metrics: Dictionary with metrics for all models
        
        Returns:
            DataFrame with comparison
        """
        comparison_df = pd.DataFrame(all_metrics).T
        comparison_df = comparison_df[['rmse', 'mae', 'r2', 'mape']]
        comparison_df = comparison_df.sort_values('rmse')
        
        logger.info("\n" + "=" * 60)
        logger.info("MODEL COMPARISON")
        logger.info("=" * 60)
        print(comparison_df.to_string())
        logger.info("=" * 60)
        
        return comparison_df
    
    def plot_predictions(self, y_true: pd.Series, y_pred: np.ndarray, 
                        model_name: str = "model", save_path: Path = None):
        """
        Plot predicted vs actual values
        
        Args:
            y_true: True values
            y_pred: Predicted values
            model_name: Name of the model
            save_path: Path to save the plot
        """
        plt.figure(figsize=(10, 6))
        
        # Scatter plot
        plt.scatter(y_true, y_pred, alpha=0.5, edgecolors='k', linewidth=0.5)
        
        # Perfect prediction line
        min_val = min(y_true.min(), y_pred.min())
        max_val = max(y_true.max(), y_pred.max())
        plt.plot([min_val, max_val], [min_val, max_val], 'r--', lw=2, label='Perfect Prediction')
        
        plt.xlabel('Actual Price', fontsize=12)
        plt.ylabel('Predicted Price', fontsize=12)
        plt.title(f'Predicted vs Actual Prices - {model_name}', fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Plot saved to {save_path}")
        
        plt.show()
    
    def plot_residuals(self, y_true: pd.Series, y_pred: np.ndarray,
                      model_name: str = "model", save_path: Path = None):
        """
        Plot residuals
        
        Args:
            y_true: True values
            y_pred: Predicted values
            model_name: Name of the model
            save_path: Path to save the plot
        """
        residuals = y_true - y_pred
        
        fig, axes = plt.subplots(1, 2, figsize=(15, 5))
        
        # Residuals vs Predicted
        axes[0].scatter(y_pred, residuals, alpha=0.5, edgecolors='k', linewidth=0.5)
        axes[0].axhline(y=0, color='r', linestyle='--', lw=2)
        axes[0].set_xlabel('Predicted Price', fontsize=12)
        axes[0].set_ylabel('Residuals', fontsize=12)
        axes[0].set_title('Residual Plot', fontsize=14, fontweight='bold')
        axes[0].grid(True, alpha=0.3)
        
        # Residuals distribution
        axes[1].hist(residuals, bins=50, edgecolor='black', alpha=0.7)
        axes[1].axvline(x=0, color='r', linestyle='--', lw=2)
        axes[1].set_xlabel('Residuals', fontsize=12)
        axes[1].set_ylabel('Frequency', fontsize=12)
        axes[1].set_title('Residuals Distribution', fontsize=14, fontweight='bold')
        axes[1].grid(True, alpha=0.3)
        
        fig.suptitle(f'{model_name} - Residual Analysis', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Plot saved to {save_path}")
        
        plt.show()
    
    def plot_feature_importance(self, importance_df: pd.DataFrame,
                               model_name: str = "model", save_path: Path = None):
        """
        Plot feature importance
        
        Args:
            importance_df: DataFrame with feature importance
            model_name: Name of the model
            save_path: Path to save the plot
        """
        if importance_df is None or len(importance_df) == 0:
            logger.warning("No feature importance data to plot")
            return
        
        plt.figure(figsize=(10, 8))
        
        # Horizontal bar plot
        plt.barh(importance_df['feature'], importance_df['importance'], color='steelblue')
        plt.xlabel('Importance', fontsize=12)
        plt.ylabel('Feature', fontsize=12)
        plt.title(f'Feature Importance - {model_name}', fontsize=14, fontweight='bold')
        plt.gca().invert_yaxis()  # Highest importance at top
        plt.grid(True, alpha=0.3, axis='x')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Plot saved to {save_path}")
        
        plt.show()
    
    def plot_model_comparison(self, comparison_df: pd.DataFrame, save_path: Path = None):
        """
        Plot comparison of all models
        
        Args:
            comparison_df: DataFrame with model comparison
            save_path: Path to save the plot
        """
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        metrics = ['rmse', 'mae', 'r2', 'mape']
        titles = ['Root Mean Squared Error', 'Mean Absolute Error', 'R² Score', 'Mean Absolute Percentage Error (%)']
        
        for idx, (metric, title) in enumerate(zip(metrics, titles)):
            ax = axes[idx // 2, idx % 2]
            
            comparison_df[metric].plot(kind='bar', ax=ax, color='steelblue', edgecolor='black')
            ax.set_title(title, fontsize=12, fontweight='bold')
            ax.set_xlabel('Model', fontsize=10)
            ax.set_ylabel(metric.upper(), fontsize=10)
            ax.grid(True, alpha=0.3, axis='y')
            ax.tick_params(axis='x', rotation=45)
        
        fig.suptitle('Model Performance Comparison', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Plot saved to {save_path}")
        
        plt.show()
    
    def save_results(self, filepath: Path):
        """Save evaluation results to JSON"""
        with open(filepath, 'w') as f:
            json.dump(self.evaluation_results, f, indent=4)
        logger.info(f"Evaluation results saved to {filepath}")
    
    def generate_report(self, models: Dict, X_test: pd.DataFrame, y_test: pd.Series,
                       feature_importance_dict: Dict[str, pd.DataFrame] = None) -> Dict:
        """
        Generate comprehensive evaluation report
        
        Args:
            models: Dictionary of trained models
            X_test: Test features
            y_test: Test target
            feature_importance_dict: Dictionary of feature importance DataFrames
        
        Returns:
            Dictionary with all evaluation results
        """
        logger.info("\n" + "=" * 60)
        logger.info("GENERATING COMPREHENSIVE EVALUATION REPORT")
        logger.info("=" * 60)
        
        # Evaluate all models
        all_metrics = self.evaluate_all_models(models, X_test, y_test)
        
        # Create comparison table
        comparison_df = self.create_comparison_table(all_metrics)
        
        # Plot model comparison
        self.plot_model_comparison(comparison_df)
        
        # For best model, create detailed plots
        best_model_name = comparison_df.index[0]
        best_model = models[best_model_name]
        
        logger.info(f"\nGenerating detailed plots for best model: {best_model_name}")
        
        y_pred = best_model.predict(X_test)
        
        # Predictions plot
        self.plot_predictions(y_test, y_pred, best_model_name)
        
        # Residuals plot
        self.plot_residuals(y_test, y_pred, best_model_name)
        
        # Feature importance plot
        if feature_importance_dict and best_model_name in feature_importance_dict:
            self.plot_feature_importance(feature_importance_dict[best_model_name], best_model_name)
        
        logger.info("\n" + "=" * 60)
        logger.info("EVALUATION REPORT COMPLETE")
        logger.info("=" * 60)
        
        return {
            'metrics': all_metrics,
            'comparison': comparison_df.to_dict(),
            'best_model': best_model_name
        }


if __name__ == "__main__":
    print("Model evaluation module - ready for use")
