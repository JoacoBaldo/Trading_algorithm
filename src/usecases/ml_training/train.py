"""
Usecase para entrenamiento de modelos de Machine Learning.
"""
from __future__ import annotations
import time
from typing import Dict, Any, Tuple
import datetime as dt
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from src.core.contracts.ml_training.ml_training_contract import (
    MLTrainingRequest,
    MLTrainingResponse,
    ModelInfo,
    TrainingMetrics,
    MLModelType,
)
from src.repositories.market_data.dynamic_repository import DynamicMarketDataRepository
from .feature_engineering import FeatureEngineering


class MLTrainingUseCase:

    def __init__(self, repository: DynamicMarketDataRepository):
        self._repo = repository

    def execute(self, request: MLTrainingRequest, graph: bool = False) -> MLTrainingResponse:
        """
        Ejecuta el entrenamiento del modelo ML.
        
        Args:
            request: Parámetros de entrenamiento
            graph: Si True, muestra gráficos de análisis antes del entrenamiento
            
        Returns:
            Respuesta con resultados del entrenamiento
        """
        start_time = time.time()
        
        try:
            # 1. Obtener datos del repositorio
            data = self._get_training_data(request)
            
            if data.empty:
                return MLTrainingResponse(
                    success=False,
                    message=f"No se encontraron datos para el activo {request.asset}"
                )
            
            # 2. Preparar dataset para clasificación
            X, y, feature_names = FeatureEngineering.prepare_classification_dataset(
                data, 
                [config.dict() for config in request.features],
                request.target_period
            )
            
            if len(X) < 100:  # Mínimo de muestras para entrenamiento de NN
                return MLTrainingResponse(
                    success=False,
                    message=f"Insuficientes datos para entrenamiento: {len(X)} muestras"
                )
            
            # 3. Mostrar gráficos si se solicita
            if graph:
                self._show_graphs(X, y, feature_names)
            
            # 4. Dividir datos
            split_idx = int(len(X) * request.train_split)
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            # 5. Entrenar modelo
            model, metrics = self._train_classification_model(
                request.model, X_train, X_test, y_train, y_test
            )
            
            # 6. Guardar modelo
            model_path = f"models/{request.asset}_{request.model.value}_{int(time.time())}.h5"
            self._save_model(model, model_path)
            
            training_time = time.time() - start_time
            
            # 7. Crear respuesta
            model_info = ModelInfo(
                model_type=request.model,
                model_path=model_path,
                feature_count=len(feature_names),
                training_samples=len(X_train),
                created_at=dt.datetime.utcnow(),
                hyperparameters=self._get_hyperparameters(request.model)
            )
            
            return MLTrainingResponse(
                success=True,
                message=f"Modelo {request.model.value} entrenado exitosamente",
                model_info=model_info,
                metrics=metrics,
                feature_importance=None,  # Para redes neuronales no es directo
                training_time_seconds=training_time
            )
            
        except Exception as e:
            return MLTrainingResponse(
                success=False,
                message=f"Error en entrenamiento: {str(e)}"
            )

    def _show_graphs(self, X: np.ndarray, y: np.ndarray, feature_names: list):
        """
        Muestra gráficos de análisis antes del entrenamiento.
        
        Args:
            X: Features de entrenamiento
            y: Variable target
            feature_names: Nombres de las features
        """
        # Crear DataFrame para facilitar visualización
        df_viz = pd.DataFrame(X, columns=feature_names)
        df_viz['target'] = y
        
        plt.figure(figsize=(20, 15))
        
        # 1. Matriz de correlación
        plt.subplot(2, 2, 1)
        correlation_matrix = df_viz.corr()
        sns.heatmap(correlation_matrix, annot=False, cmap='coolwarm', center=0, 
                   square=True, cbar_kws={'shrink': 0.8})
        plt.title('Matriz de Correlación entre Features', fontsize=14, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        plt.yticks(rotation=0)
        
        # 2. Gráfico de dispersión: Target vs Features (muestra las primeras 10 features)
        plt.subplot(2, 2, 2)
        features_to_plot = min(10, len(feature_names))
        
        for i in range(features_to_plot):
            plt.scatter(X[:, i], y, alpha=0.6, s=20, label=feature_names[i] if i < 5 else "")
        
        plt.xlabel('Features (valores)', fontsize=12)
        plt.ylabel('Target (0/1)', fontsize=12)
        plt.title('Target vs Features', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        if features_to_plot <= 5:
            plt.legend()
        
        # 3. Distribución del Target
        plt.subplot(2, 2, 3)
        target_counts = pd.Series(y).value_counts()
        plt.bar(target_counts.index, target_counts.values, color=['skyblue', 'salmon'])
        plt.xlabel('Target', fontsize=12)
        plt.ylabel('Frecuencia', fontsize=12)
        plt.title('Distribución del Target', fontsize=14, fontweight='bold')
        plt.xticks([0, 1], ['Bajada (0)', 'Subida (1)'])
        
        # 4. Promedio de features por clase
        plt.subplot(2, 2, 4)
        class_0_mean = df_viz[df_viz['target'] == 0].drop('target', axis=1).mean()
        class_1_mean = df_viz[df_viz['target'] == 1].drop('target', axis=1).mean()
        
        features_subset = min(15, len(feature_names))  # Limitar para legibilidad
        x_pos = np.arange(features_subset)
        
        plt.bar(x_pos - 0.2, class_0_mean[:features_subset], 0.4, 
                label='Bajada (0)', alpha=0.7, color='lightcoral')
        plt.bar(x_pos + 0.2, class_1_mean[:features_subset], 0.4, 
                label='Subida (1)', alpha=0.7, color='lightgreen')
        
        plt.xlabel('Features', fontsize=12)
        plt.ylabel('Valor Promedio', fontsize=12)
        plt.title('Promedio de Features por Clase', fontsize=14, fontweight='bold')
        plt.xticks(x_pos, feature_names[:features_subset], rotation=45, ha='right')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.show()
        
        # Imprimir estadísticas básicas
        print(f"\n📊 Estadísticas del Dataset:")
        print(f"Total de muestras: {len(X)}")
        print(f"Total de features: {len(feature_names)}")
        print(f"Clase 0 (Bajada): {sum(y == 0)} muestras ({sum(y == 0)/len(y)*100:.1f}%)")
        print(f"Clase 1 (Subida): {sum(y == 1)} muestras ({sum(y == 1)/len(y)*100:.1f}%)")
        print(f"Features con mayor correlación con target:")
        
        correlations = df_viz.corr()['target'].abs().sort_values(ascending=False)
        for i, (feature, corr) in enumerate(correlations[1:6].items()):  # Excluir target
            print(f"  {i+1}. {feature}: {corr:.3f}")


    def _get_training_data(self, request: MLTrainingRequest) -> pd.DataFrame:
        """Obtiene datos históricos para entrenamiento."""
        records = self._repo.get_asset_data(
            asset=request.asset,
            limit=None  # Obtener todos los datos disponibles
        )
        
        if not records:
            return pd.DataFrame()
        
        # Convertir a DataFrame
        data_list = []
        for record in records:
            data_list.append({
                'timestamp': record.timestamp,
                'open': record.open,
                'high': record.high,
                'low': record.low,
                'close': record.close,
                'volume': record.volume
            })
        
        df = pd.DataFrame(data_list)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp').reset_index(drop=True)
        
        # Aplicar filtros de fecha si se especifican
        if request.start_date:
            df = df[df['timestamp'] >= request.start_date]
        if request.end_date:
            df = df[df['timestamp'] <= request.end_date]
        
        return df

    def _train_classification_model(self, model_type: MLModelType, X_train, X_test, y_train, y_test):
        """Entrena el modelo de clasificación según el tipo especificado."""
        
        if model_type == MLModelType.NEURAL_NETWORK:
            return self._train_neural_network(X_train, X_test, y_train, y_test)
        elif model_type == MLModelType.LOGISTIC_REGRESSION:
            return self._train_logistic_regression(X_train, X_test, y_train, y_test)
        else:
            raise ValueError(f"Modelo {model_type} no implementado aún")

    def _train_neural_network(self, X_train, X_test, y_train, y_test) -> Tuple:
        """Entrena red neuronal con PyTorch."""
        try:
            import torch
            import torch.nn as nn
            import torch.optim as optim
            from torch.utils.data import DataLoader, TensorDataset
            from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
        except ImportError:
            raise ImportError("PyTorch no está instalado. Instala con: pip install torch")
        
        # Convertir datos a tensores
        X_train_tensor = torch.FloatTensor(X_train)
        X_test_tensor = torch.FloatTensor(X_test)
        y_train_tensor = torch.FloatTensor(y_train).unsqueeze(1)
        y_test_tensor = torch.FloatTensor(y_test).unsqueeze(1)
        
        # Crear datasets y dataloaders
        train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
        train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
        
        # Definir arquitectura de la red neuronal con 3 capas ocultas
        class NeuralNetwork(nn.Module):
            def __init__(self, input_size):
                super(NeuralNetwork, self).__init__()
                self.layer1 = nn.Linear(input_size, 128)
                self.layer2 = nn.Linear(128, 64)
                self.layer3 = nn.Linear(64, 32)
                self.layer4 = nn.Linear(32, 1)
                self.dropout1 = nn.Dropout(0.3)
                self.dropout2 = nn.Dropout(0.3)
                self.dropout3 = nn.Dropout(0.2)
                self.activation = nn.Sigmoid()
                
            def forward(self, x):
                x = self.activation(self.layer1(x))
                x = self.dropout1(x)
                x = self.activation(self.layer2(x))
                x = self.dropout2(x)
                x = self.activation(self.layer3(x))
                x = self.dropout3(x)
                x = torch.sigmoid(self.layer4(x))
                return x
        
        # Inicializar modelo
        model = NeuralNetwork(X_train.shape[1])
        criterion = nn.BCELoss()
        optimizer = optim.Adam(model.parameters(), weight_decay=0.01)  # L2 regularization
        
        # Entrenamiento
        model.train()
        epochs_no_improve = 0
        best_val_loss = float('inf')
        
        for epoch in range(100):
            total_loss = 0
            for batch_X, batch_y in train_loader:
                optimizer.zero_grad()
                outputs = model(batch_X)
                loss = criterion(outputs, batch_y)
                loss.backward()
                optimizer.step()
                total_loss += loss.item()
            
            # Validación
            model.eval()
            with torch.no_grad():
                val_split_idx = int(0.8 * len(X_train_tensor))
                val_outputs = model(X_train_tensor[val_split_idx:])
                val_loss = criterion(val_outputs, y_train_tensor[val_split_idx:])
            
            # Early stopping
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                epochs_no_improve = 0
                best_model_state = model.state_dict().copy()
            else:
                epochs_no_improve += 1
                if epochs_no_improve >= 10:
                    break
            
            model.train()
        
        # Cargar mejor modelo
        model.load_state_dict(best_model_state)
        model.eval()
        
        # Predicciones
        with torch.no_grad():
            y_pred_proba = model(X_test_tensor).numpy().flatten()
            y_pred = (y_pred_proba > 0.5).astype(int)
        
        # Métricas
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        auc_roc = roc_auc_score(y_test, y_pred_proba)
        conf_matrix = confusion_matrix(y_test, y_pred).tolist()
        
        metrics = TrainingMetrics(
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1,
            auc_roc=auc_roc,
            confusion_matrix=conf_matrix
        )
        
        return model, metrics

    def _train_logistic_regression(self, X_train, X_test, y_train, y_test) -> Tuple:
        """Entrena regresión logística como baseline."""
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
        
        model = LogisticRegression(random_state=42, max_iter=1000)
        model.fit(X_train, y_train)
        
        # Predicciones
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]
        
        # Métricas
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        auc_roc = roc_auc_score(y_test, y_pred_proba)
        conf_matrix = confusion_matrix(y_test, y_pred).tolist()
        
        metrics = TrainingMetrics(
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1,
            auc_roc=auc_roc,
            confusion_matrix=conf_matrix
        )
        
        return model, metrics

    def _save_model(self, model, path: str):
        """Guarda el modelo entrenado."""
        import os
        
        os.makedirs('models', exist_ok=True)
        
        # Verificar si es un modelo de PyTorch
        if hasattr(model, 'state_dict'):
            import torch
            torch.save(model.state_dict(), path.replace('.h5', '.pth'))
        else:  # Modelo de scikit-learn
            import pickle
            with open(path.replace('.h5', '.pkl'), 'wb') as f:
                pickle.dump(model, f)

    def _get_hyperparameters(self, model_type: MLModelType) -> Dict[str, Any]:
        """Retorna hiperparámetros del modelo."""
        if model_type == MLModelType.NEURAL_NETWORK:
            return {
                "architecture": "Linear(128)-Sigmoid-Dropout(0.3)-Linear(64)-Sigmoid-Dropout(0.3)-Linear(32)-Sigmoid-Dropout(0.2)-Linear(1)-Sigmoid",
                "activation": "sigmoid",
                "hidden_layers": 3,
                "regularization": "L2(weight_decay=0.01)",
                "optimizer": "Adam",
                "loss": "BCELoss",
                "epochs": 100,
                "batch_size": 32,
                "framework": "PyTorch"
            }
        elif model_type == MLModelType.LOGISTIC_REGRESSION:
            return {"random_state": 42, "max_iter": 1000}
        else:
            return {}
