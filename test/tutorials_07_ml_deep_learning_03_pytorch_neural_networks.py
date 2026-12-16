"""Auto-generated from tutorials/07_ml_deep_learning/03_pytorch_neural_networks.md. Do not edit by hand."""

# Source: tutorials/07_ml_deep_learning/03_pytorch_neural_networks.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 28
    (28, 'import torch\n\nprint("PyTorch:", torch.__version__)\nprint("CUDA available:", torch.cuda.is_available())\n\ndevice = torch.device("cuda" if torch.cuda.is_available() else "cpu")\nprint("Using:", device)\n\n# Create tensors\na = torch.tensor([1, 2, 3, 4])\nb = torch.randn(3, 3)\nzeros = torch.zeros(2, 3)\nones = torch.ones(2, 3, dtype=torch.float32)\n\nprint(a, a.dtype)\nprint(b)\nprint(zeros)\nprint(ones)\n\n# Move to device\nb = b.to(device)\nprint(b.device)'),
    # Block at source line 56
    (56, 'x = torch.randn(4, 3)\nprint("shape:", x.shape)\nprint("dtype:", x.dtype)\nprint("device:", x.device)\n\n# Reshape and transpose\nprint(x.view(3, 4).shape)\nprint(x.T.shape)\nprint(x.reshape(-1).shape)'),
    # Block at source line 69
    (69, 'x = torch.tensor([[1.0, 2.0], [3.0, 4.0]])\ny = torch.tensor([[5.0, 6.0], [7.0, 8.0]])\n\nprint(x + y)\nprint(x * y)             # element-wise\nprint(x @ y)             # matrix multiplication\nprint(torch.matmul(x, y))\nprint(x.mean(), x.sum(), x.max())'),
    # Block at source line 81
    (81, 'import numpy as np\n\narray = np.array([1.0, 2.0, 3.0])\ntensor = torch.from_numpy(array)      # shares memory when possible\nback = tensor.numpy()\n\nprint(tensor, back)'),
    # Block at source line 98
    (98, 'x = torch.tensor([2.0], requires_grad=True)\ny = x ** 2 + 5\n\ny.backward()\nprint(x.grad)   # dy/dx = 2x = 4.0'),
    # Block at source line 108
    (108, 'x = torch.tensor([1.0], requires_grad=True)\nfor _ in range(3):\n    y = x ** 2\n    y.backward()\n    print(x.grad)\n    x.grad.zero_()'),
    # Block at source line 122
    (122, 'import torch.nn as nn\n\nclass SimpleClassifier(nn.Module):\n    def __init__(self, input_size, hidden_size, num_classes):\n        super().__init__()\n        self.network = nn.Sequential(\n            nn.Linear(input_size, hidden_size),\n            nn.ReLU(),\n            nn.Linear(hidden_size, num_classes),\n        )\n\n    def forward(self, x):\n        return self.network(x)\n\nmodel = SimpleClassifier(input_size=4, hidden_size=16, num_classes=3)\nprint(model)'),
    # Block at source line 144
    (144, 'class TwoHiddenLayerClassifier(nn.Module):\n    def __init__(self, input_size, num_classes):\n        super().__init__()\n        self.fc1 = nn.Linear(input_size, 128)\n        self.fc2 = nn.Linear(128, 64)\n        self.fc3 = nn.Linear(64, num_classes)\n        self.relu = nn.ReLU()\n        self.dropout = nn.Dropout(0.2)\n\n    def forward(self, x):\n        x = self.relu(self.fc1(x))\n        x = self.dropout(x)\n        x = self.relu(self.fc2(x))\n        return self.fc3(x)\n\nprint(TwoHiddenLayerClassifier(4, 3))'),
    # Block at source line 168
    (168, 'from sklearn.datasets import load_iris\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.preprocessing import StandardScaler\n\nfrom torch.utils.data import DataLoader, TensorDataset\n\niris = load_iris(as_frame=True).frame\nX = iris.drop(columns="target").to_numpy(dtype="float32")\ny = iris["target"].to_numpy(dtype="int64")\n\nX_train, X_test, y_train, y_test = train_test_split(\n    X, y, test_size=0.2, random_state=42, stratify=y\n)\n\nscaler = StandardScaler()\nX_train = scaler.fit_transform(X_train).astype("float32")\nX_test = scaler.transform(X_test).astype("float32")\n\nX_train_t = torch.tensor(X_train, dtype=torch.float32)\ny_train_t = torch.tensor(y_train, dtype=torch.long)\nX_test_t = torch.tensor(X_test, dtype=torch.float32)\ny_test_t = torch.tensor(y_test, dtype=torch.long)\n\ntrain_loader = DataLoader(\n    TensorDataset(X_train_t, y_train_t),\n    batch_size=16,\n    shuffle=True,\n)\n\nprint(X_train_t.shape, y_train_t.shape)\nprint(len(train_loader))'),
    # Block at source line 203
    (203, 'torch.manual_seed(42)\nnp.random.seed(42)\n\nif torch.cuda.is_available():\n    torch.cuda.manual_seed_all(42)'),
    # Block at source line 213
    (213, 'torch.use_deterministic_algorithms(True)'),
    # Block at source line 229
    (229, 'import torch.optim as optim\n\nmodel = SimpleClassifier(input_size=4, hidden_size=16, num_classes=3).to(device)\n\ncriterion = nn.CrossEntropyLoss()\noptimizer = optim.Adam(model.parameters(), lr=0.01)\n\nX_train_t = X_train_t.to(device)\ny_train_t = y_train_t.to(device)\n\nfor epoch in range(100):\n    model.train()\n    epoch_loss = 0.0\n\n    for batch_X, batch_y in train_loader:\n        batch_X = batch_X.to(device)\n        batch_y = batch_y.to(device)\n\n        # 1. Forward\n        outputs = model(batch_X)\n        loss = criterion(outputs, batch_y)\n\n        # 2. Backward\n        optimizer.zero_grad()\n        loss.backward()\n\n        # 3. Update\n        optimizer.step()\n\n        epoch_loss += loss.item() * batch_X.size(0)\n\n    if (epoch + 1) % 20 == 0:\n        print(f"epoch {epoch + 1:3d} | loss {epoch_loss / len(train_loader.dataset):.4f}")'),
    # Block at source line 289
    (289, 'from sklearn.metrics import accuracy_score, classification_report, confusion_matrix\n\nmodel.eval()\nX_test_t = X_test_t.to(device)\ny_test_t = y_test_t.to(device)\n\nwith torch.no_grad():\n    logits = model(X_test_t)\n    predictions = logits.argmax(dim=1)\n\nprint("Accuracy:", accuracy_score(y_test_t.cpu(), predictions.cpu()))\nprint(confusion_matrix(y_test_t.cpu(), predictions.cpu()))\nprint(classification_report(y_test_t.cpu(), predictions.cpu(), target_names=iris["target"].unique().astype(str)))'),
    # Block at source line 311
    (311, 'from sklearn.model_selection import train_test_split as split\n\nX_tr, X_val, y_tr, y_val = split(\n    X_train, y_train, test_size=0.2, random_state=42, stratify=y_train\n)\n\nval_X = torch.tensor(X_val, dtype=torch.float32).to(device)\nval_y = torch.tensor(y_val, dtype=torch.long).to(device)\n\nbest_val_loss = float("inf")\npatience = 10\nepochs_without_improvement = 0\n\nfor epoch in range(100):\n    model.train()\n    for batch_X, batch_y in DataLoader(\n        TensorDataset(\n            torch.tensor(X_tr, dtype=torch.float32),\n            torch.tensor(y_tr, dtype=torch.long),\n        ),\n        batch_size=16,\n        shuffle=True,\n    ):\n        batch_X = batch_X.to(device)\n        batch_y = batch_y.to(device)\n\n        optimizer.zero_grad()\n        loss = criterion(model(batch_X), batch_y)\n        loss.backward()\n        optimizer.step()\n\n    model.eval()\n    with torch.no_grad():\n        val_logits = model(val_X)\n        val_loss = criterion(val_logits, val_y).item()\n\n    if val_loss < best_val_loss:\n        best_val_loss = val_loss\n        epochs_without_improvement = 0\n    else:\n        epochs_without_improvement += 1\n        if epochs_without_improvement >= patience:\n            print(f"Early stopping at epoch {epoch + 1}")\n            break\n\nprint(f"Best validation loss: {best_val_loss:.4f}")'),
    # Block at source line 367
    (367, 'from pathlib import Path\nimport tempfile\n\ntmp = Path(tempfile.mkdtemp())\nmodel_path = tmp / "iris_model.pt"\n\ntorch.save(model.state_dict(), model_path)\n\nloaded_model = SimpleClassifier(4, 16, 3).to(device)\nloaded_model.load_state_dict(torch.load(model_path, map_location=device, weights_only=True))\nloaded_model.eval()\n\nwith torch.no_grad():\n    print(loaded_model(X_test_t[:3]).argmax(dim=1))'),
    # Block at source line 407
    (407, '# Mixed precision on CUDA (optional)\nif torch.cuda.is_available():\n    scaler_amp = torch.cuda.amp.GradScaler()\n\n    with torch.autocast(device_type="cuda", dtype=torch.float16):\n        logits = model(X_train_t[:16])\n\n    print(logits.dtype)\nelse:\n    print("Mixed precision example requires CUDA.")'),
    # Block at source line 435
    (435, '# Guarded MLflow logging for a Fabric notebook\ntry:\n    import mlflow\n\n    with mlflow.start_run(run_name="iris-torch"):\n        mlflow.log_params({"hidden_size": 16, "epochs": 100, "lr": 0.01})\n        mlflow.log_metric("test_accuracy", float(accuracy_score(y_test_t.cpu(), predictions.cpu())))\n        mlflow.pytorch.log_model(model, "model")\n    print("Logged to MLflow")\nexcept Exception as exc:\n    print(f"MLflow is optional outside Fabric: {exc}")'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
