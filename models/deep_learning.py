"""
نماذج التعلم العميق المتقدمة
Ensemble: LSTM + GRU + CNN + Transformer
"""
import numpy as np
import pandas as pd
from typing import Tuple, Dict
from sklearn.preprocessing import MinMaxScaler
import warnings

warnings.filterwarnings('ignore')


class DeepLearningEngine:
    """محرك التعلم العميق"""

    def __init__(self, sequence_length: int = 60, epochs: int = 100, batch_size: int = 32):
        self.sequence_length = sequence_length
        self.epochs = epochs
        self.batch_size = batch_size

        self.model = None
        self.feature_scaler = MinMaxScaler()
        self.target_scaler = MinMaxScaler()
        self.feature_columns = None

    def _build_ensemble_model(self, input_shape: Tuple[int, int]):
        """بناء نموذج مجمع متقدم"""
        import tensorflow as tf
        from tensorflow.keras.models import Model
        from tensorflow.keras.layers import (
            Input, LSTM, GRU, Dense, Dropout, Concatenate,
            MultiHeadAttention, LayerNormalization, GlobalAveragePooling1D,
            Bidirectional, Conv1D, MaxPooling1D, BatchNormalization
        )

        inputs = Input(shape=input_shape, name='main_input')

        # فرع LSTM
        lstm = Bidirectional(LSTM(64, return_sequences=True, dropout=0.2))(inputs)
        lstm = Bidirectional(LSTM(32, return_sequences=False, dropout=0.2))(lstm)
        lstm = Dense(32, activation='relu')(lstm)
        lstm = BatchNormalization()(lstm)

        # فرع GRU
        gru = Bidirectional(GRU(64, return_sequences=True, dropout=0.2))(inputs)
        gru = Bidirectional(GRU(32, return_sequences=False, dropout=0.2))(gru)
        gru = Dense(32, activation='relu')(gru)
        gru = BatchNormalization()(gru)

        # فرع CNN
        cnn = Conv1D(64, kernel_size=3, activation='relu', padding='same')(inputs)
        cnn = MaxPooling1D(pool_size=2)(cnn)
        cnn = Conv1D(32, kernel_size=3, activation='relu', padding='same')(cnn)
        cnn = GlobalAveragePooling1D()(cnn)
        cnn = Dense(32, activation='relu')(cnn)
        cnn = BatchNormalization()(cnn)

        # فرع Transformer
        transformer_input = Dense(64)(inputs)
        attention = MultiHeadAttention(num_heads=4, key_dim=16)(transformer_input, transformer_input)
        attention = LayerNormalization()(attention + transformer_input)
        ff = Dense(128, activation='relu')(attention)
        ff = Dense(64)(ff)
        transformer = LayerNormalization()(ff + attention)
        transformer = GlobalAveragePooling1D()(transformer)
        transformer = Dense(32, activation='relu')(transformer)

        # دمج
        merged = Concatenate()([lstm, gru, cnn, transformer])
        x = Dense(64, activation='relu')(merged)
        x = BatchNormalization()(x)
        x = Dropout(0.3)(x)
        x = Dense(32, activation='relu')(x)
        x = Dropout(0.2)(x)

        # مخرجات
        price_output = Dense(1, name='price_output')(x)
        direction_output = Dense(3, activation='softmax', name='direction_output')(x)

        model = Model(inputs=inputs, outputs=[price_output, direction_output])

        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
            loss={'price_output': 'huber', 'direction_output': 'categorical_crossentropy'},
            loss_weights={'price_output': 1.0, 'direction_output': 0.5},
            metrics={'price_output': ['mae'], 'direction_output': ['accuracy']}
        )

        return model

    def prepare_data(self, df: pd.DataFrame, target_col: str = 'close') -> Tuple:
        """تحضير البيانات"""
        exclude_cols = [target_col, 'signals_detail']
        self.feature_columns = [col for col in df.columns
                                if col not in exclude_cols and df[col].dtype in ['float64', 'int64']]

        features = df[self.feature_columns].values
        target = df[target_col].values.reshape(-1, 1)

        # اتجاه السعر
        price_change = df[target_col].pct_change().shift(-1).fillna(0).values
        direction = np.zeros((len(price_change), 3))
        for i, change in enumerate(price_change):
            if change > 0.01:
                direction[i] = [1, 0, 0]
            elif change < -0.01:
                direction[i] = [0, 1, 0]
            else:
                direction[i] = [0, 0, 1]

        features_scaled = self.feature_scaler.fit_transform(features)
        target_scaled = self.target_scaler.fit_transform(target)

        X, y_price, y_direction = [], [], []
        for i in range(self.sequence_length, len(features_scaled) - 1):
            X.append(features_scaled[i - self.sequence_length:i])
            y_price.append(target_scaled[i])
            y_direction.append(direction[i])

        return np.array(X), np.array(y_price), np.array(y_direction)

    def train(self, df: pd.DataFrame) -> Dict:
        """تدريب النموذج"""
        from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau

        X, y_price, y_direction = self.prepare_data(df)

        split_idx = int(len(X) * 0.8)
        X_train, X_val = X[:split_idx], X[split_idx:]
        y_price_train, y_price_val = y_price[:split_idx], y_price[split_idx:]
        y_dir_train, y_dir_val = y_direction[:split_idx], y_direction[split_idx:]

        self.model = self._build_ensemble_model((X.shape[1], X.shape[2]))

        callbacks = [
            EarlyStopping(monitor='val_loss', patience=15, restore_best_weights=True),
            ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=5, min_lr=1e-6)
        ]

        history = self.model.fit(
            X_train,
            {'price_output': y_price_train, 'direction_output': y_dir_train},
            validation_data=(X_val, {'price_output': y_price_val, 'direction_output': y_dir_val}),
            epochs=self.epochs,
            batch_size=self.batch_size,
            callbacks=callbacks,
            verbose=1
        )

        return {'history': history.history}

    def predict(self, df: pd.DataFrame) -> Dict:
        """التنبؤ"""
        if self.model is None:
            raise ValueError("النموذج غير مدرب")

        features = df[self.feature_columns].values
        features_scaled = self.feature_scaler.transform(features)

        X = features_scaled[-self.sequence_length:].reshape(1, self.sequence_length, len(self.feature_columns))

        price_pred, direction_pred = self.model.predict(X, verbose=0)

        predicted_price = self.target_scaler.inverse_transform(price_pred)[0][0]
        direction_probs = direction_pred[0]
        direction_labels = ['up', 'down', 'neutral']
        predicted_direction = direction_labels[np.argmax(direction_probs)]

        current_price = df['close'].iloc[-1]
        price_change_pct = (predicted_price - current_price) / current_price * 100

        if predicted_direction == 'up':
            dl_signal = min(1, direction_probs[0] * (1 + abs(price_change_pct) / 10))
        elif predicted_direction == 'down':
            dl_signal = -min(1, direction_probs[1] * (1 + abs(price_change_pct) / 10))
        else:
            dl_signal = 0

        return {
            'predicted_price': predicted_price,
            'current_price': current_price,
            'price_change_pct': price_change_pct,
            'predicted_direction': predicted_direction,
            'direction_confidence': float(np.max(direction_probs)),
            'dl_signal': dl_signal
        }