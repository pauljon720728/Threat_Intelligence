import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import os

def train_model(model, train_data, val_data, epochs=5, batch_size=32):
    X_train_text, X_train_sent, y_train = train_data
    X_val_text, X_val_sent, y_val = val_data
    
    history = model.fit(
        [X_train_text, X_train_sent], y_train,
        validation_data=([X_val_text, X_val_sent], y_val),
        epochs=epochs,
        batch_size=batch_size,
        verbose=1
    )
    return history

def evaluate_model(model, test_data, model_name, output_dir="results"):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    X_test_text, X_test_sent, y_test = test_data
    
    # Predictions
    y_pred_prob = model.predict([X_test_text, X_test_sent])
    y_pred = (y_pred_prob > 0.5).astype(int)
    
    # Metrics
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    
    print(f"\n--- {model_name} Evaluation ---")
    print(f"Accuracy:  {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall:    {rec:.4f}")
    print(f"F1-Score:  {f1:.4f}")
    
    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    plt.figure(figsize=(6, 4))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=['Genuine', 'Fake'], 
                yticklabels=['Genuine', 'Fake'])
    plt.title(f'Confusion Matrix: {model_name}')
    plt.xlabel('Predicted')
    plt.ylabel('Actual')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, f'{model_name}_cm.png'))
    plt.close()
    
    return {
        'model': model_name,
        'accuracy': acc,
        'precision': prec,
        'recall': rec,
        'f1_score': f1
    }
