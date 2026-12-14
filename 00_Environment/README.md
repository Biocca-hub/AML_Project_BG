### Environment setup
All analyses were run locally on macOS (Apple M1 Pro, 16 GB RAM) using Visual Studio Code with the Jupyter extension. A dedicated Python virtual environment (`.venv`, Python 3.13.0) was created in the project root to isolate the project dependencies from the system installation. After activating the environment, the required packages were installed with `pip`: `requests` (UniProtKB REST API queries), `numpy` and `pandas` (data handling), `scikit-learn` (SVM, Random Forest, evaluation), `matplotlib` and `seaborn` (plots), `esm` (ESM Cambrian protein language model, which also installs PyTorch and Hugging Face `transformers`), `lightning` (PyTorch Lightning, used to train the MLP classifier) and `ipykernel` (to use the environment as a Jupyter kernel). The `.venv` folder is excluded from version control via `.gitignore`.

To reproduce the environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Long-running jobs
The MLP grid search (`06_MLP/scripts/06_train_mlp.py`, 243 trainings) was run from the terminal rather than from a notebook, inside a `screen` session so that it kept running after closing the terminal, and with `caffeinate -i` to prevent the Mac from going to sleep:
```bash
screen -S mlp
cd 06_MLP/scripts
source ../../.venv/bin/activate
caffeinate -i python 06_train_mlp.py
```
Progress is shown by a `tqdm` progress bar and written to `06_MLP/output/mlp_log.txt`; results are saved after every cross-validation round.