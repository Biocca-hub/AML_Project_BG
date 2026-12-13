# IMPORTS

import torch
import torch.nn as nn
import lightning.pytorch as pl
from lightning.pytorch.callbacks import EarlyStopping

# MCC AND F1

def mcc_f1(logits, y, threshold=0.5):
    """
    MCC and F1 score of binary predictions obtained by thresholding
    the predicted probabilities (sigmoid of the logits).
    """
    pred = (torch.sigmoid(logits) >= threshold).float()
    tp = ((pred == 1) & (y == 1)).sum().item()
    fp = ((pred == 1) & (y == 0)).sum().item()
    fn = ((pred == 0) & (y == 1)).sum().item()
    tn = ((pred == 0) & (y == 0)).sum().item()
    den = ((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)) ** 0.5
    mcc = (tp * tn - fp * fn) / den if den > 0 else 0.0
    f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) > 0 else 0.0
    return mcc, f1

# EARLY STOPPING WITH WARMUP 

class EarlyStoppingWithWarmup(EarlyStopping):
    """Early stopping that is disabled during the first `warmup` epochs."""

    def __init__(self, warmup=10, **kwargs):
        kwargs.setdefault("check_on_train_epoch_end", False)
        super().__init__(**kwargs)
        self.warmup = warmup

    def on_validation_end(self, trainer, pl_module):
        if (
            self._check_on_train_epoch_end
            or self._should_skip_check(trainer)
            or trainer.current_epoch < self.warmup
        ):
            return
        self._run_early_stopping_check(trainer)

# MULTILAYER PERCEPTRON (binary classification)

class MLP(pl.LightningModule):
    """
    MLP for binary classification (signal peptide yes/no).

    The network returns one logit per protein; the loss is
    BCEWithLogitsLoss with `pos_weight` to compensate for the
    class imbalance. The validation MCC (threshold 0.5) defines
    the best epoch, whose weights are kept in memory.
    """

    def __init__(self, input_dim, hidden_dims, activation, dpout, pos_weight,
                 lr=1e-3, weight_decay=1e-4):
        super().__init__()

        # architecture
        layers = []
        prev_dim = input_dim
        for h in hidden_dims:
            layers.append(nn.Linear(prev_dim, h))
            layers.append(nn.ReLU() if activation == "relu" else nn.Sigmoid())
            layers.append(nn.Dropout(dpout))
            prev_dim = h
        layers.append(nn.Linear(prev_dim, 1))          # one logit
        self.model = nn.Sequential(*layers)

        # loss: positives weighted by n_negatives / n_positives
        self.loss_fn = nn.BCEWithLogitsLoss(pos_weight=torch.tensor([float(pos_weight)]))
        self.lr = lr
        self.weight_decay = weight_decay

        # histories (one value per epoch)
        self.train_loss_history = []
        self.val_loss_history = []
        self.val_mcc_history = []

        # best epoch
        self.best_val_mcc = -float("inf")
        self.best_epoch = None
        self.best_state = None

        self.train_losses_epoch = []

    def forward(self, x):
        return self.model(x).view(-1)

    def load_best_weights(self):
        """Restore the weights of the best epoch (call after trainer.fit)."""
        if self.best_state is not None:
            self.load_state_dict(self.best_state)

    # training 

    def on_train_epoch_start(self):
        self.train_losses_epoch = []

    def training_step(self, batch, batch_idx):
        x, y = batch
        loss = self.loss_fn(self(x), y)
        self.train_losses_epoch.append(loss.detach())
        return loss

    def on_train_epoch_end(self):
        self.train_loss_history.append(torch.stack(self.train_losses_epoch).mean().item())

    # validation 

    def on_validation_epoch_start(self):
        self.val_logits = []
        self.val_targets = []

    def validation_step(self, batch, batch_idx):
        x, y = batch
        self.val_logits.append(self(x).detach())
        self.val_targets.append(y)

    def on_validation_epoch_end(self):
        logits = torch.cat(self.val_logits)
        y = torch.cat(self.val_targets)

        loss = self.loss_fn(logits, y)
        mcc, f1 = mcc_f1(logits, y)

        self.log("val_loss", loss)
        self.log("val_mcc", mcc)
        self.log("val_f1", f1)

        if self.trainer.sanity_checking:
            return

        self.val_loss_history.append(loss.item())
        self.val_mcc_history.append(mcc)

        if mcc > self.best_val_mcc:
            self.best_val_mcc = mcc
            self.best_epoch = self.current_epoch
            # .clone() is essential: otherwise the copy follows the live weights
            self.best_state = {k: v.detach().clone() for k, v in self.state_dict().items()}

    # optimizer 

    def configure_optimizers(self):
        return torch.optim.AdamW(self.parameters(), lr=self.lr, weight_decay=self.weight_decay)