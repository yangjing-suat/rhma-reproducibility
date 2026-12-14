"""Recompute the paper's diagnostic tables and render its four history/schedule plots."""
import argparse
import csv
import math
from pathlib import Path
from statistics import fmean
import subprocess
import sys


def write_table(folder, name, columns, rows):
    with (folder / (name + ".csv")).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tables-only", action="store_true",
                        help="Run the checks and compute tables without graphics dependencies.")
    args = parser.parse_args()
    # These quantities are calculated and checked when the module is loaded.
    import verify_data as checked
    base = Path(__file__).resolve().parent
    out = base / "tables"
    out.mkdir(exist_ok=True)
    errors = []
    intervals = []
    for case in checked.cases:
        end, cut = checked.ends[case[0]], checked.cuts[case[0]]
        f, h, l = [fmean(checked.windows[case, m, 0, end]) for m in checked.inputs]
        errors.append([case, f, h, l, h-f, 100*(1-f/h), l-f, 100*(1-f/l)])
        for start, stop in ((0, cut), (cut, end)):
            intervals.append([case, start, stop] + [
                fmean(checked.windows[case, m, start, stop]) for m in checked.methods
            ])
    write_table(out, "Table_10_errors",
                ["case", "RHMA_pct", "CFP_pct", "LEP_pct", "delta_H_pp", "R_H_pct",
                 "delta_L_pp", "R_L_pct"], errors)
    write_table(out, "Table_S28",
                ["case", "start_s", "end_s", *checked.methods], intervals)

    # Compute the RMS discrepancy separately for each execution, then average.
    forces = checked.forces
    discrepancies = []
    for method in checked.methods:
        row = [method]
        for case in ("3.1", "3.2"):
            ref = forces[case, "Reference", "1"]
            runs = [series for (c, m, r), series in forces.items() if c == case and m == method]
            for col in ("CD", "CL"):
                rms = [math.sqrt(fmean((float(x[col])-float(y[col]))**2
                                        for x, y in zip(series, ref, strict=True)))
                       for series in runs]
                row.append(fmean(rms))
        discrepancies.append(row)
    write_table(out, "Table_S29", ["method", "3.1_CD", "3.1_CL", "3.2_CD", "3.2_CL"],
                discrepancies)
    print("Wrote the error columns of Table 10 and the values of Tables S28 and S29.")
    if not args.tables_only:
        for script in ("plot_adoption.py", "plot_histories.py"):
            subprocess.run([sys.executable, str(base / script)], cwd=base, check=True)
        print("Wrote Figures 3, 4, S21 and S22 in figures/.")


if __name__ == "__main__":
    main()
