"""Fine-tune MobileNetV3-Large on HAM10000 (lesion-level split) and evaluate once on test.

* class imbalance: cross-entropy with class weights ~ 1/sqrt(class frequency);
* model selection: epoch with the best validation balanced accuracy;
* calibration: temperature scaling fitted on validation logits (probabilities are shown to users, FR-04);
* the test split is evaluated once, after selection, and the numbers are written to ml/reports/.
"""

import argparse
import json
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.metrics import balanced_accuracy_score
from torch.utils.data import DataLoader

from .baseline import git_commit
from .config import CHECKPOINT_DIR, CLASSES, DATA_DIR, REPORT_DIR, SEED, SPLIT_DIR
from .data import SkinDataset, eval_transform, train_transform
from .metrics import bootstrap_ci, point_metrics, threshold_table
from .model import ARCH, build_model

IMG_DIR = DATA_DIR / "ham10000" / "images"


@torch.no_grad()
def predict_logits(model, loader) -> tuple[np.ndarray, np.ndarray]:
    model.eval()
    out, ys = [], []
    for x, y in loader:
        out.append(model(x))
        ys.append(y)
    return torch.cat(out).numpy(), torch.cat(ys).numpy()


def fit_temperature(logits: np.ndarray, y: np.ndarray) -> float:
    lt, yt = torch.tensor(logits), torch.tensor(y)
    log_t = torch.zeros(1, requires_grad=True)
    opt = torch.optim.LBFGS([log_t], lr=0.1, max_iter=200)

    def closure():
        opt.zero_grad()
        loss = nn.functional.cross_entropy(lt / log_t.exp(), yt)
        loss.backward()
        return loss

    opt.step(closure)
    return float(log_t.exp())


def softmax(z: np.ndarray) -> np.ndarray:
    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--size", type=int, default=192)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()

    torch.manual_seed(SEED)
    np.random.seed(SEED)
    torch.set_num_threads(2)

    ds = {s: SkinDataset(SPLIT_DIR / f"ham10000_{s}.csv", IMG_DIR,
                         train_transform(args.size) if s == "train" else eval_transform(args.size))
          for s in ("train", "val", "test")}
    g = torch.Generator().manual_seed(SEED)
    dl_train = DataLoader(ds["train"], batch_size=args.batch_size, shuffle=True, num_workers=args.workers,
                          generator=g, drop_last=True, persistent_workers=True)
    dl_val = DataLoader(ds["val"], batch_size=64, num_workers=args.workers)
    dl_test = DataLoader(ds["test"], batch_size=64, num_workers=args.workers)

    counts = np.bincount(ds["train"].targets, minlength=len(CLASSES))
    weights = 1.0 / np.sqrt(counts)
    weights = weights / weights.mean()
    criterion = nn.CrossEntropyLoss(weight=torch.tensor(weights, dtype=torch.float32), label_smoothing=0.05)

    model = build_model(len(CLASSES), pretrained=True)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)
    steps = args.epochs * len(dl_train)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=args.lr, total_steps=steps, pct_start=0.15)

    CHECKPOINT_DIR.mkdir(exist_ok=True)
    best_path = CHECKPOINT_DIR / "best.pt"
    history, best = [], -1.0
    for epoch in range(1, args.epochs + 1):
        model.train()
        t0, total, n = time.time(), 0.0, 0
        for x, y in dl_train:
            opt.zero_grad()
            loss = criterion(model(x), y)
            loss.backward()
            opt.step()
            sched.step()
            total += float(loss) * len(y)
            n += len(y)
        vlogits, vy = predict_logits(model, dl_val)
        vbacc = balanced_accuracy_score(vy, vlogits.argmax(1))
        history.append({"epoch": epoch, "train_loss": total / n, "val_balanced_accuracy": float(vbacc),
                        "seconds": round(time.time() - t0, 1)})
        print(json.dumps(history[-1]), flush=True)
        if vbacc > best:
            best = vbacc
            torch.save({"state_dict": model.state_dict(), "epoch": epoch, "size": args.size}, best_path)

    ckpt = torch.load(best_path, weights_only=True)
    model.load_state_dict(ckpt["state_dict"])
    vlogits, vy = predict_logits(model, dl_val)
    temperature = fit_temperature(vlogits, vy)
    tlogits, ty = predict_logits(model, dl_test)
    probs_raw, probs = softmax(tlogits), softmax(tlogits / temperature)
    groups = pd.read_csv(SPLIT_DIR / "ham10000_test.csv")["lesion_id"].to_numpy()
    np.save(CHECKPOINT_DIR / "test_probs.npy", probs)

    report = {
        "experiment": "finetune_mobilenetv3_large",
        "date_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "code_commit": git_commit(), "seed": SEED, "split": "ml/splits/ham10000_{train,val,test}.csv",
        "arch": ARCH, "input_size": args.size, "epochs": args.epochs, "batch_size": args.batch_size,
        "lr": args.lr, "optimizer": "AdamW(wd=1e-4) + OneCycleLR", "loss": "CE, weights 1/sqrt(freq), ls=0.05",
        "class_weights": dict(zip(CLASSES, map(float, weights), strict=True)),
        "hardware": "CPU only, 2 threads",
        "history": history, "selected_epoch": ckpt["epoch"], "temperature": temperature,
        "classes": CLASSES,
        "test": point_metrics(probs, ty),
        "test_ece_before_temperature": point_metrics(probs_raw, ty)["ece_top1"],
        "test_bootstrap_95ci": bootstrap_ci(probs, ty, groups),
        "test_high_risk_threshold_table": threshold_table(probs, ty),
    }
    REPORT_DIR.mkdir(exist_ok=True)
    (REPORT_DIR / "finetune_test_metrics.json").write_text(json.dumps(report, indent=2))
    (CHECKPOINT_DIR / "meta.json").write_text(json.dumps({"temperature": temperature, "size": args.size}))
    print(json.dumps({k: report["test"][k] for k in ("balanced_accuracy", "macro_f1", "macro_auroc")}))


if __name__ == "__main__":
    main()
