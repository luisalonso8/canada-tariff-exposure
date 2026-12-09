import pandas as pd

status = pd.read_csv("data/processed/product_status.csv", dtype=str)
listed = pd.read_csv("data/processed/hts_codes_proc-11046.csv", dtype=str)

duty = status[
    (status.basis == "alcohol")
    & (status.date == "2026-08-22")
    & (status.status == "duty")
]
extra = sorted(set(duty.hts_code) - set(listed.hts_code))

print(len(extra), "codes with duty on Aug 22 but not listed in 11046")
for code in extra:
    parents = [p for p in listed.hts_code if code.startswith(p)]
    print(code, parents)
