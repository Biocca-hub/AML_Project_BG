# IMPORTS 

import os
import itertools
import logging
import warnings

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader, TensorDataset
import lightning.pytorch as pl
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm

from mlp_model import MLP, EarlyStoppingWithWarmup

# PATHS AND DATA

emb_in = "../output/esmc_mean_frag90.npy"
ids_in = "../output/esmc_ids.tsv"
dataset_in = "../../02_data_preparation/output/dataset.tsv"
out_dir = "../output/"

E = np.load(emb_in).astype(np.float32)
ids = pd.read_csv(ids_in, sep="\t")
data = pd.read_csv(dataset_in, sep="\t")

# rows of E, ids and data are matched by position: check it
assert len(E) == len(ids) == len(data)
assert (ids["UniProt_ID"].values == data["UniProt_ID"].values).all()

y = data["Class"].values.astype(np.float32)
fold = data["Fold"].values

# SETTINGS

seed = 42
bench_seeds = [42, 43, 44]
batch_size = 64
max_ep = 300
pat = 20
warm = 10

inputs = ["raw", "normalized"]
architectures = [[128], [256], [256, 64], [512, 128]]
activations = ["relu", "sigmoid"]
dpouts = [0.1, 0.3, 0.5]

# Quick end-to-end check: 1 configuration and a few epochs.
SMOKE_TEST = False
if SMOKE_TEST:
    max_ep, pat, warm = 5, 2, 1
    architectures, activations, dpouts = [[128]], ["relu"], [0.1]

arch_by_name = {str(h): h for h in architectures}
configs = list(itertools.product(architectures, activations, dpouts))

for name in ("lightning.pytorch", "lightning.fabric"):
    logging.getLogger(name).setLevel(logging.WARNING)
warnings.filterwarnings("ignore", message=".*does not have many workers.*")

sns.set_theme(style="whitegrid", font="Times New Roman")
plt.rcParams["font.family"] = "Times New Roman"

# HELPERS

def make_inputs(train_idx, kind):
    """
    Return a function giving the input tensor for any set of rows.
    'normalized': z-score per dimension with mean and SD of the
    training rows only; 'raw': embeddings as they are.
    """
    if kind == "normalized":
        mu = E[train_idx].mean(axis=0)
        sd = E[train_idx].std(axis=0) + 1e-8
    else:
        mu, sd = 0.0, 1.0
    return lambda idx: torch.tensor((E[idx] - mu) / sd, dtype=torch.float32)


def fit_model(train_idx, val_idx, inputs_of, h, a, d, run_seed):
    """Train one MLP with early stopping on val_idx; return it with the weights of its best epoch."""
    pl.seed_everything(run_seed, workers=True)

    pos_weight = (y[train_idx] == 0).sum() / (y[train_idx] == 1).sum()

    train_loader = DataLoader(TensorDataset(inputs_of(train_idx), torch.tensor(y[train_idx])),
                              batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(TensorDataset(inputs_of(val_idx), torch.tensor(y[val_idx])),
                            batch_size=len(val_idx))

    model = MLP(input_dim=E.shape[1], hidden_dims=h, activation=a, dpout=d, pos_weight=pos_weight)
    early_stopping = EarlyStoppingWithWarmup(monitor="val_mcc", mode="max", patience=pat, warmup=warm)

    trainer = pl.Trainer(
        max_epochs=max_ep,
        callbacks=[early_stopping],
        accelerator="cpu",              # small MLP: CPU is faster than MPS
        devices=1,
        logger=False,
        enable_checkpointing=False,
        enable_progress_bar=False,
        enable_model_summary=False,
        num_sanity_val_steps=0,
    )
    trainer.fit(model, train_loader, val_loader)
    model.load_best_weights()
    return model


@torch.no_grad()
def predict(model, inputs_of, idx):
    """Predicted probabilities, with dropout switched off."""
    model.eval()
    return torch.sigmoid(model(inputs_of(idx))).numpy()


def confusion(y_true, y_pred):
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    TP = int(((y_pred == 1) & (y_true == 1)).sum())
    FP = int(((y_pred == 1) & (y_true == 0)).sum())
    FN = int(((y_pred == 0) & (y_true == 1)).sum())
    TN = int(((y_pred == 0) & (y_true == 0)).sum())
    return TP, FP, FN, TN


def metrics(TP, FP, FN, TN):
    acc = (TP + TN) / (TP + TN + FP + FN)
    prec = TP / (TP + FP) if (TP + FP) > 0 else 0.0
    rec = TP / (TP + FN) if (TP + FN) > 0 else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
    den = ((TP + FP) * (TP + FN) * (TN + FP) * (TN + FN)) ** 0.5
    mcc = (TP * TN - FP * FN) / den if den > 0 else 0.0
    return {"Accuracy": acc, "Precision": prec, "Recall": rec, "F1": f1, "MCC": mcc}


def log(msg):
    tqdm.write(msg)
    log_file.write(msg + "\n")
    log_file.flush()

# CROSS-VALIDATION (same rounds as von Heijne and SVM)

os.makedirs(out_dir, exist_ok=True)
log_file = open(out_dir + "mlp_log.txt", "w")

progress = tqdm(total=5 * len(inputs) * len(configs) + len(bench_seeds), desc="trainings", unit="fit")
rows = []

for r in range(1, 6):
    val_fold = r
    test_fold = r % 5 + 1
    tr = np.where(~np.isin(fold, [0, val_fold, test_fold]))[0]
    va = np.where(fold == val_fold)[0]
    te = np.where(fold == test_fold)[0]

    for kind in inputs:
        inputs_of = make_inputs(tr, kind)          # normalisation fitted on the training folds only

        for h, a, d in configs:
            model = fit_model(tr, va, inputs_of, h, a, d, seed)
            progress.update(1)

            te_pred = (predict(model, inputs_of, te) >= 0.5).astype(int)
            counts = confusion(y[te], te_pred)

            row = {"Round": r, "Input": kind, "Architecture": str(h), "Activation": a, "Dropout": d,
                   "Val_MCC": model.best_val_mcc, "Best_epoch": model.best_epoch,
                   "TP": counts[0], "FP": counts[1], "FN": counts[2], "TN": counts[3]}
            row.update(metrics(*counts))
            rows.append(row)
            log(f"round {r} | {kind} {h} {a} {d} | val MCC {model.best_val_mcc:.3f} "
                f"| test MCC {row['MCC']:.3f} | best epoch {model.best_epoch}")

    # saved after every round, so a stopped run keeps its results
    pd.DataFrame(rows).to_csv(out_dir + "mlp_cv_results.tsv", sep="\t", index=False)

cv = pd.DataFrame(rows)

# MODEL SELECTION (highest mean validation MCC over the 5 rounds)

cfg_cols = ["Input", "Architecture", "Activation", "Dropout"]
summary = (cv.groupby(cfg_cols)
             .agg(Val_MCC_mean=("Val_MCC", "mean"),
                  Test_MCC_mean=("MCC", "mean"),
                  Test_MCC_sd=("MCC", lambda s: s.std(ddof=0)),
                  Test_F1_mean=("F1", "mean"))
             .reset_index()
             .sort_values("Val_MCC_mean", ascending=False))
summary.to_csv(out_dir + "mlp_cv_summary.tsv", sep="\t", index=False)

# raw vs normalized: best configuration of each input type
summary.groupby("Input").head(1).to_csv(out_dir + "mlp_raw_vs_normalized.tsv", sep="\t", index=False)

best = summary.iloc[0]
best_kind, best_h = best["Input"], arch_by_name[best["Architecture"]]
best_a, best_d = best["Activation"], float(best["Dropout"])
log(f"Selected configuration: {best_kind} {best_h} {best_a} {best_d} "
    f"(mean val MCC {best['Val_MCC_mean']:.3f}, mean test MCC {best['Test_MCC_mean']:.3f})")

# cross-validation performance of the selected configuration
sel = cv[(cv["Input"] == best_kind) & (cv["Architecture"] == best["Architecture"]) &
         (cv["Activation"] == best_a) & (cv["Dropout"] == best_d)]
cols = ["Accuracy", "Precision", "Recall", "F1", "MCC"]
pd.DataFrame({"Mean": sel[cols].mean(), "SD": sel[cols].std(ddof=0)}).to_csv(
    out_dir + "mlp_cv_selected.tsv", sep="\t")

# BENCHMARKING (train folds 1-4, early stopping on fold 5, 3 seeds)

tr = np.where(np.isin(fold, [1, 2, 3, 4]))[0]
va = np.where(fold == 5)[0]
be = np.where(fold == 0)[0]
inputs_of = make_inputs(tr, best_kind)

bench_rows, probs = [], []
for s in bench_seeds:
    model = fit_model(tr, va, inputs_of, best_h, best_a, best_d, s)
    progress.update(1)
    p = predict(model, inputs_of, be)
    probs.append(p)
    counts = confusion(y[be], (p >= 0.5).astype(int))
    row = {"Run": f"seed {s}", "Best_epoch": model.best_epoch,
           "TP": counts[0], "FP": counts[1], "FN": counts[2], "TN": counts[3]}
    row.update(metrics(*counts))
    bench_rows.append(row)
    if s == seed:
        curve_model = model

bench = pd.DataFrame(bench_rows)
mean_row = {"Run": "mean"}
sd_row = {"Run": "SD"}
for c in cols:
    mean_row[c] = bench[c].mean()
    sd_row[c] = bench[c].std(ddof=0)

# ensemble: mean probability of the 3 runs (used for the error analysis)
ens_prob = np.mean(probs, axis=0)
ens_pred = (ens_prob >= 0.5).astype(int)
counts = confusion(y[be], ens_pred)
ens_row = {"Run": "ensemble (mean probability)", "TP": counts[0], "FP": counts[1], "FN": counts[2], "TN": counts[3]}
ens_row.update(metrics(*counts))

bench = pd.concat([bench, pd.DataFrame([mean_row, sd_row, ens_row])], ignore_index=True)
bench.to_csv(out_dir + "mlp_benchmark_results.tsv", sep="\t", index=False)

pd.DataFrame({"UniProt_ID": data["UniProt_ID"].values[be], "Class": y[be].astype(int),
              "Probability": ens_prob, "Prediction": ens_pred}).to_csv(
    out_dir + "predictions_benchmark.tsv", sep="\t", index=False)

log(f"Benchmark MCC: {mean_row['MCC']:.3f} ± {sd_row['MCC']:.3f} (3 seeds); ensemble {ens_row['MCC']:.3f}")
progress.close()

# FIGURES

blues = sns.color_palette("Blues", 6)

# training curves of the benchmark model (seed 42)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
ax1.plot(curve_model.train_loss_history, color=blues[3], label="Training")
ax1.plot(curve_model.val_loss_history, color=blues[5], label="Validation")
ax1.set_xlabel("Epoch")
ax1.set_ylabel("Loss (weighted BCE)")
ax1.legend()
ax2.plot(curve_model.val_mcc_history, color=blues[5])
ax2.axvline(curve_model.best_epoch, color=blues[3], linestyle="--", label=f"best epoch = {curve_model.best_epoch}")
ax2.set_xlabel("Epoch")
ax2.set_ylabel("Validation MCC")
ax2.legend()
plt.tight_layout()
plt.savefig(out_dir + "mlp_training_curves.png", dpi=300, bbox_inches="tight")
plt.close()

# raw vs normalized: mean validation MCC of every configuration
plt.figure(figsize=(5, 4.5))
sns.boxplot(data=summary, x="Input", y="Val_MCC_mean", hue="Input", order=inputs,
            palette=[blues[2], blues[4]], legend=False)
sns.stripplot(data=summary, x="Input", y="Val_MCC_mean", order=inputs, color="black", size=4)
plt.ylabel("Mean validation MCC (5 rounds)")
plt.xlabel("")
plt.title("Raw vs normalized embeddings")
plt.tight_layout()
plt.savefig(out_dir + "mlp_raw_vs_normalized.png", dpi=300, bbox_inches="tight")
plt.close()

# confusion matrix of the ensemble on the benchmarking set
cm = np.array([[ens_row["TP"], ens_row["FN"]], [ens_row["FP"], ens_row["TN"]]])
plt.figure(figsize=(4.8, 4))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", cbar=False, annot_kws={"size": 14},
            xticklabels=["Predicted SP", "Predicted non-SP"], yticklabels=["SP", "Non-SP"])
plt.ylabel("True class")
plt.title("Benchmarking set – MLP (ESM C embeddings)")
plt.tight_layout()
plt.savefig(out_dir + "mlp_cm_benchmark.png", dpi=300, bbox_inches="tight")
plt.close()

log_file.close()