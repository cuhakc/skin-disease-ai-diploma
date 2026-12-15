# Shared configuration

`classes.json` is the single source of truth for the disease classes used by the ML module, the backend and (through `GET /classes`) the mobile app: class codes and order, RU/KK/EN names, risk level, recommendation texts, the disclaimer and the low-confidence threshold.

The taxonomy is the 7 HAM10000 diagnostic categories [3]. Risk levels: `mel`, `bcc`, `akiec` = high (malignant or pre-malignant), others = low. Clinical review of names, risk levels and wording is pending (supervisor / medical expert).

Environment variables for the backend are listed in the root `.env.example`.
