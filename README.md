# Receding-horizon mesh adaptation for incompressible flows

This supplementary archive accompanies *Receding-Horizon Mesh Adaptation for Incompressible Flows Using Physics-Regularized Neural Forecasts*. It contains scalar time series for six flow cases and code for reproducing selected figures and tables. The finite element fields, trained networks and solver code are outside this archive.

## Reproduction

Extract all files into one directory. Use Python 3.10 or later with NumPy and Matplotlib. Run the following command from that directory.

    python reproduce.py

The script checks the inputs, integrates the recorded error and reference energies, evaluates the force discrepancies and writes the following files.

- figures/Figure_3.pdf, Figure_4.pdf, Figure_S21.pdf and Figure_S22.pdf contain the plots used in the article and supplement.
- tables/Table_10_errors.csv contains the three trajectory errors, two absolute gaps in percentage points and two relative reductions in percent. The recorded wall times are outside this calculation.
- tables/Table_S28.csv contains the interval errors for all six cases and five methods in percent.
- tables/Table_S29.csv contains the root-mean-square discrepancies in cylinder drag and lift for Cases 3.1 and 3.2.

CSV outputs retain extra precision. Round only after forming the indicated averages or ratios. To generate only the tables and run the numerical checks using the Python standard library, run the following command.

    python reproduce.py --tables-only

The standalone commands python verify_data.py, python plot_adoption.py and python plot_histories.py run the checks or create the plots separately. No training, flow solve, spatial quadrature or surface traction integration is needed to reproduce these results.

## Run identifiers

All times are in seconds. Cases 1.1 and 1.2 are jets (16 s), 2.1 and 2.2 are periodic vortices (8 s), and 3.1 and 3.2 are cylinder flows (6 s). The sampling interval is 0.05 s. The run number identifies an execution within each case and method.

- RHMA, CFP and LEP use the same planner with neural forecasts, a held field and linear extrapolation, respectively. Each has two executions at fixed settings per case.
- AMR0.5 denotes Share-AMR with a 0.5 s review interval. BAMG2 denotes Hessian-BAMG with a 2 s interval. Each has one execution per case.
- Reference identifies the comparison solution in each cylinder force series.

## Velocity data and mesh schedules

- velocity_energies.csv contains the spatial integrals of squared velocity error (e2) and squared reference velocity (r2) for all 48 executions. Both have units of squared speed times area in the numerical coordinates of the case. At a mesh change, minus denotes the value just before transfer and plus the value just after. At the first and last sample a single value supplies both sides. adopted_mesh is one at initialization and at subsequent mesh adoptions.
- curves_per_run.csv contains the pre- and post-transfer instantaneous percentages, cumulative percentage through the current time and the same adoption flag (new_mesh). Instantaneous error equals 100 times the square root of e2/r2. Undefined ratios are blank. Figures 4 and S21 average available execution curves separately on each side of a transfer.
- intervals_per_run.csv and run_integrals.csv contain the time integrals over each two-second segment and the full trajectory, respectively. For each sampling interval, use the trapezoid rule with the plus value at its start and the minus value at its end. Integrate e2 and r2 separately. The interval error in percent is 100 times the square root of the ratio of these integrals.
- intervals.csv gives Table S28. Each method column is the arithmetic mean of the per-execution percentages for the listed time window.
- mesh_adoption.csv supplies Figure 3. Slashes separate adoption times, including initialization. Percentages are means of the full-trajectory errors. The two relative reductions use the unrounded means and equal 100 times one minus the ratio of the RHMA error to the baseline error. The schedule flags compare adoption times across inputs and across repeated executions.

## Cylinder forces

cylinder_force_series.csv contains 120 positive-time samples per execution, including the two reference series. CD and CL are dimensionless drag and lift coefficients from symmetric surface traction with unit density, mean inlet speed 1 and diameter 0.1. Samples at mesh changes precede transfer. Figure S22 shows the reference and the RHMA and AMR0.5 execution means.

cylinder_force_metrics.csv lists the temporal mean of CD, the root mean square of CL, and the root mean square discrepancies of CD and CL relative to the corresponding reference at matched times. To obtain Table S29, first compute each discrepancy per execution, then average those values by case and method. No phase shift is applied.
