# Lesson 14: Deep Learning with PyTorch

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 5: Machine Learning and Deep Learning](../README.md#part-5-machine-learning-and-deep-learning) › **Lesson 14 of 26**

[⬅️ Previous: Unsupervised learning](02_unsupervised_learning.md) · [Next: Advanced Python for analysts ➡️](../08_advanced_topics/01_advanced_features.md)

---
<!-- nav:end -->

## Overview
Deep learning is a subset of machine learning based on neural networks. **PyTorch** is the most popular framework for research because it is flexible, Pythonic, and easy to debug.

For tabular data, tree-based models often beat neural networks. Deep learning shines with:

- images, audio, text, and other unstructured data;
- very large datasets;
- custom architectures and loss functions;
- transfer learning from pretrained models.

> **Fabric note:** PyTorch runs on the CPU/GPU of a Fabric notebook's driver or Spark pool, depending on the runtime. For large-scale distributed training, use dedicated GPU compute outside Fabric or Spark-based training frameworks. Keep the trained model and metrics in MLflow.

---

## 1. Tensors
A **tensor** is a multi-dimensional array. It is similar to a NumPy array but can run on a GPU and track gradients.

```python
import torch

print("PyTorch:", torch.__version__)
print("CUDA available:", torch.cuda.is_available())

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("Using:", device)

# Create tensors
a = torch.tensor([1, 2, 3, 4])
b = torch.randn(3, 3)
zeros = torch.zeros(2, 3)
ones = torch.ones(2, 3, dtype=torch.float32)

print(a, a.dtype)
print(b)
print(zeros)
print(ones)

# Move to device
b = b.to(device)
print(b.device)
```

### Shape, dtype, and device
These are the three things to check when a PyTorch operation fails.

```python
x = torch.randn(4, 3)
print("shape:", x.shape)
print("dtype:", x.dtype)
print("device:", x.device)

# Reshape and transpose
print(x.view(3, 4).shape)
print(x.T.shape)
print(x.reshape(-1).shape)
```

### Common operations
```python
x = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
y = torch.tensor([[5.0, 6.0], [7.0, 8.0]])

print(x + y)
print(x * y)             # element-wise
print(x @ y)             # matrix multiplication
print(torch.matmul(x, y))
print(x.mean(), x.sum(), x.max())
```

### NumPy interoperability
```python
import numpy as np

array = np.array([1.0, 2.0, 3.0])
tensor = torch.from_numpy(array)      # shares memory when possible
back = tensor.numpy()

print(tensor, back)
```

Be careful with shared memory: modifying the NumPy array can change the tensor, and vice versa.

---

## 2. Autograd: automatic differentiation
PyTorch records operations on tensors with `requires_grad=True` and computes gradients with `.backward()`.

```python
x = torch.tensor([2.0], requires_grad=True)
y = x ** 2 + 5

y.backward()
print(x.grad)   # dy/dx = 2x = 4.0
```

Gradient accumulation is additive, so clear gradients before each backward pass in a training loop.

```python
x = torch.tensor([1.0], requires_grad=True)
for _ in range(3):
    y = x ** 2
    y.backward()
    print(x.grad)
    x.grad.zero_()
```

---

## 3. Building a neural network
A network is a class that inherits from `nn.Module`. You define layers in `__init__` and the data flow in `forward`.

```python
import torch.nn as nn

class SimpleClassifier(nn.Module):
    def __init__(self, input_size, hidden_size, num_classes):
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(input_size, hidden_size),
            nn.ReLU(),
            nn.Linear(hidden_size, num_classes),
        )

    def forward(self, x):
        return self.network(x)

model = SimpleClassifier(input_size=4, hidden_size=16, num_classes=3)
print(model)
```

### Why `nn.Sequential`?
For a simple stack of layers, `nn.Sequential` is concise and less error-prone. For branching, skip connections, or multiple inputs, write the `forward` method explicitly.

```python
class TwoHiddenLayerClassifier(nn.Module):
    def __init__(self, input_size, num_classes):
        super().__init__()
        self.fc1 = nn.Linear(input_size, 128)
        self.fc2 = nn.Linear(128, 64)
        self.fc3 = nn.Linear(64, num_classes)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.2)

    def forward(self, x):
        x = self.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.relu(self.fc2(x))
        return self.fc3(x)

print(TwoHiddenLayerClassifier(4, 3))
```

---

## 4. Data preparation
We will use the Iris dataset for a fast, CPU-only example.

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from torch.utils.data import DataLoader, TensorDataset

iris = load_iris(as_frame=True).frame
X = iris.drop(columns="target").to_numpy(dtype="float32")
y = iris["target"].to_numpy(dtype="int64")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

scaler = StandardScaler()
X_train = scaler.fit_transform(X_train).astype("float32")
X_test = scaler.transform(X_test).astype("float32")

X_train_t = torch.tensor(X_train, dtype=torch.float32)
y_train_t = torch.tensor(y_train, dtype=torch.long)
X_test_t = torch.tensor(X_test, dtype=torch.float32)
y_test_t = torch.tensor(y_test, dtype=torch.long)

train_loader = DataLoader(
    TensorDataset(X_train_t, y_train_t),
    batch_size=16,
    shuffle=True,
)

print(X_train_t.shape, y_train_t.shape)
print(len(train_loader))
```

### Reproducibility
```python
torch.manual_seed(42)
np.random.seed(42)

if torch.cuda.is_available():
    torch.cuda.manual_seed_all(42)
```

For fully deterministic training, also set:

```python
torch.use_deterministic_algorithms(True)
```

This can reduce performance and may fail for some operations. Use it when reproducibility is more important than speed.

---

## 5. The training loop
Training repeats four steps:

1. **Forward pass:** compute predictions.
2. **Loss:** measure how wrong the predictions are.
3. **Backward pass:** compute gradients.
4. **Optimizer step:** update the weights.

```python
import torch.optim as optim

model = SimpleClassifier(input_size=4, hidden_size=16, num_classes=3).to(device)

criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.01)

X_train_t = X_train_t.to(device)
y_train_t = y_train_t.to(device)

for epoch in range(100):
    model.train()
    epoch_loss = 0.0

    for batch_X, batch_y in train_loader:
        batch_X = batch_X.to(device)
        batch_y = batch_y.to(device)

        # 1. Forward
        outputs = model(batch_X)
        loss = criterion(outputs, batch_y)

        # 2. Backward
        optimizer.zero_grad()
        loss.backward()

        # 3. Update
        optimizer.step()

        epoch_loss += loss.item() * batch_X.size(0)

    if (epoch + 1) % 20 == 0:
        print(f"epoch {epoch + 1:3d} | loss {epoch_loss / len(train_loader.dataset):.4f}")
```

### Why `model.train()`?
It enables training-specific behavior such as dropout and batch normalization updates. `model.eval()` disables them for evaluation.

### Loss functions
| Task | Loss | Output layer |
| --- | --- | --- |
| Multi-class classification | `nn.CrossEntropyLoss()` | Raw logits, `num_classes` units |
| Binary classification | `nn.BCEWithLogitsLoss()` | One logit |
| Regression | `nn.MSELoss()` or `nn.L1Loss()` | One unit |
| Multi-label classification | `nn.BCEWithLogitsLoss()` | One logit per label |

`CrossEntropyLoss` expects **raw logits**, not softmax probabilities. Do not add a `Softmax` layer before it.

### Optimizers
| Optimizer | When to start |
| --- | --- |
| `Adam` | Good default |
| `AdamW` | Transformers / weight decay |
| `SGD` with momentum | Classic vision models; often generalizes well |
| `RMSprop` | Some sequence models |

---

## 6. Evaluation
```python
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

model.eval()
X_test_t = X_test_t.to(device)
y_test_t = y_test_t.to(device)

with torch.no_grad():
    logits = model(X_test_t)
    predictions = logits.argmax(dim=1)

print("Accuracy:", accuracy_score(y_test_t.cpu(), predictions.cpu()))
print(confusion_matrix(y_test_t.cpu(), predictions.cpu()))
print(classification_report(y_test_t.cpu(), predictions.cpu(), target_names=iris["target"].unique().astype(str)))
```

### Why `torch.no_grad()`?
Evaluation does not need gradients. Disabling them saves memory and time.

### Validation and early stopping
A real training loop should monitor a validation set, not the training loss.

```python
from sklearn.model_selection import train_test_split as split

X_tr, X_val, y_tr, y_val = split(
    X_train, y_train, test_size=0.2, random_state=42, stratify=y_train
)

val_X = torch.tensor(X_val, dtype=torch.float32).to(device)
val_y = torch.tensor(y_val, dtype=torch.long).to(device)

best_val_loss = float("inf")
patience = 10
epochs_without_improvement = 0

for epoch in range(100):
    model.train()
    for batch_X, batch_y in DataLoader(
        TensorDataset(
            torch.tensor(X_tr, dtype=torch.float32),
            torch.tensor(y_tr, dtype=torch.long),
        ),
        batch_size=16,
        shuffle=True,
    ):
        batch_X = batch_X.to(device)
        batch_y = batch_y.to(device)

        optimizer.zero_grad()
        loss = criterion(model(batch_X), batch_y)
        loss.backward()
        optimizer.step()

    model.eval()
    with torch.no_grad():
        val_logits = model(val_X)
        val_loss = criterion(val_logits, val_y).item()

    if val_loss < best_val_loss:
        best_val_loss = val_loss
        epochs_without_improvement = 0
    else:
        epochs_without_improvement += 1
        if epochs_without_improvement >= patience:
            print(f"Early stopping at epoch {epoch + 1}")
            break

print(f"Best validation loss: {best_val_loss:.4f}")
```

Early stopping prevents the model from memorizing the training set. It is a form of regularization.

---

## 7. Saving and loading
Save the **state dictionary**, not the whole model object. It is smaller and more portable.

```python
from pathlib import Path
import tempfile

tmp = Path(tempfile.mkdtemp())
model_path = tmp / "iris_model.pt"

torch.save(model.state_dict(), model_path)

loaded_model = SimpleClassifier(4, 16, 3).to(device)
loaded_model.load_state_dict(torch.load(model_path, map_location=device, weights_only=True))
loaded_model.eval()

with torch.no_grad():
    print(loaded_model(X_test_t[:3]).argmax(dim=1))
```

### What to record
- model architecture (code);
- state dictionary;
- preprocessing/scaler;
- class labels;
- PyTorch version;
- random seed;
- training data snapshot or hash.

A state dictionary without the architecture and preprocessing is not reproducible.

---

## 8. GPU and performance notes
| Concern | Recommendation |
| --- | --- |
| Device mismatch | Move model and data to the same device |
| Slow data loading | Increase `num_workers`, preprocess once, use memory-mapped arrays |
| Out of memory | Reduce batch size, use gradient accumulation, mixed precision |
| Overfitting | Dropout, weight decay, early stopping, more data |
| Unstable loss | Lower learning rate, check label ranges, check logits vs. probabilities |
| Non-determinism | Set seeds; use deterministic algorithms if required |

```python
# Mixed precision on CUDA (optional)
if torch.cuda.is_available():
    scaler_amp = torch.cuda.amp.GradScaler()

    with torch.autocast(device_type="cuda", dtype=torch.float16):
        logits = model(X_train_t[:16])

    print(logits.dtype)
else:
    print("Mixed precision example requires CUDA.")
```

The Tensor Cores on modern NVIDIA GPUs can make float16/bfloat16 training much faster. Validate accuracy before adopting it.

---

## 9. Deep learning in Microsoft Fabric
| Task | Recommendation |
| --- | --- |
| Small CPU models | Train in a Fabric notebook |
| Large vision/LLM training | Use dedicated GPU compute; Fabric is not a general-purpose GPU training cluster |
| Data preparation | Spark/Polars for large tables; write tensors/Parquet to OneLake |
| Experiment tracking | MLflow in Fabric |
| Model registry | Fabric MLflow model registry |
| Batch inference | Notebook/pipeline reads Delta, runs `model.eval()`, writes predictions to Delta |
| Power BI | Read prediction tables; do not run PyTorch inside a semantic model |

```python
# Guarded MLflow logging for a Fabric notebook
try:
    import mlflow

    with mlflow.start_run(run_name="iris-torch"):
        mlflow.log_params({"hidden_size": 16, "epochs": 100, "lr": 0.01})
        mlflow.log_metric("test_accuracy", float(accuracy_score(y_test_t.cpu(), predictions.cpu())))
        mlflow.pytorch.log_model(model, "model")
    print("Logged to MLflow")
except Exception as exc:
    print(f"MLflow is optional outside Fabric: {exc}")
```

---

## 🏆 Challenge Exercise: The Digit Recognizer
1. **Goal:** Build a classifier for handwritten digits (0–9).
2. **Input size:** Each image is 28×28 pixels. What is the flattened `input_size`?
3. **Output size:** What should `num_classes` be?
4. **Architecture:** Write a network with two hidden layers (128 and 64 units), ReLU activations, and dropout.
5. **Training:** Use `CrossEntropyLoss` and `Adam`, with a validation split and early stopping.
6. **Evaluation:** Report accuracy, a confusion matrix, and per-class F1.
7. **Bonus:** Load the actual MNIST data with `torchvision.datasets.MNIST` (requires `torchvision`) and train for a few epochs.
8. **Fabric bonus:** log the model and metrics to MLflow and write test predictions to a Delta table.

---

<!-- footer-nav:start -->
[⬅️ Previous: Unsupervised learning](02_unsupervised_learning.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Advanced Python for analysts ➡️](../08_advanced_topics/01_advanced_features.md)
<!-- footer-nav:end -->
