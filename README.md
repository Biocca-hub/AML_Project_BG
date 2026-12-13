### Environment setup
All analyses were run locally on macOS (Apple M1 Pro, 16 GB RAM) using Visual Studio Code with the Jupyter extension. A dedicated Python virtual environment (`.venv`, Python 3.13.0) was created in the project root to isolate the project dependencies from the system installation. After activating the environment, the required packages were installed with `pip`: `requests` (UniProtKB REST API queries), `numpy` and `pandas` (data handling), `scikit-learn` (SVM and MLP models, evaluation metrics), `matplotlib` and `seaborn` (plots), `esm` (ESM Cambrian protein embeddings, which also installs PyTorch) and `ipykernel` (to use the environment as a Jupyter kernel). The `.venv` folder is excluded from version control via `.gitignore`.

To reproduce the environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```