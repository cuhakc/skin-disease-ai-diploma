"""Lesion-level stratified split of HAM10000 (docs/08: patient-level split).

HAM10000 has no patient ID, only `lesion_id` (several images of the same
lesion). All images of one lesion go to the same subset. Because patients are
not identified, two different lesions of the same person may still fall into
different subsets: this is a stated limitation (docs/08).

Output (committed): ml/splits/ham10000_{train,val,test}.csv
"""

import argparse
from pathlib import Path

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from .config import DATA_DIR, SEED, SPLIT_DIR


def lesion_level_split(meta: pd.DataFrame, seed: int = SEED, n_folds: int = 7):
    """~1/7 test, ~1/7 validation, rest train; stratified by label, grouped by lesion."""
    sgkf = StratifiedGroupKFold(n_splits=n_folds, shuffle=True, random_state=seed)
    folds = list(sgkf.split(meta, meta["label"], groups=meta["lesion_id"]))
    test_idx = folds[0][1]
    val_idx = folds[1][1]
    assigned = set(test_idx) | set(val_idx)
    train_idx = [i for i in range(len(meta)) if i not in assigned]
    parts = {"train": meta.iloc[train_idx], "val": meta.iloc[val_idx], "test": meta.iloc[test_idx]}
    names = list(parts)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            overlap = set(parts[a]["lesion_id"]) & set(parts[b]["lesion_id"])
            assert not overlap, f"lesion leakage between {a} and {b}: {len(overlap)}"
    return parts


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--metadata", type=Path, default=DATA_DIR / "ham10000" / "metadata.csv")
    ap.add_argument("--seed", type=int, default=SEED)
    args = ap.parse_args()
    meta = pd.read_csv(args.metadata)
    parts = lesion_level_split(meta, args.seed)
    SPLIT_DIR.mkdir(exist_ok=True)
    for name, df in parts.items():
        df[["image_id", "lesion_id", "label"]].sort_values("image_id").to_csv(
            SPLIT_DIR / f"ham10000_{name}.csv", index=False)
    table = pd.DataFrame({k: v["label"].value_counts() for k, v in parts.items()}).fillna(0).astype(int)
    table.loc["TOTAL images"] = [len(v) for v in parts.values()]
    table.loc["TOTAL lesions"] = [v["lesion_id"].nunique() for v in parts.values()]
    print(table.to_string())


if __name__ == "__main__":
    main()
