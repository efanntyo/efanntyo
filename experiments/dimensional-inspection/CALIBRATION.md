# Synthetic pitch sensitivity

This separate deterministic study varies the supplied pixel pitch for the existing four-by-three-cell rectangle. It does not estimate physical camera uncertainty or modify the inspection CLI. No probability distribution, confidence interval, calibration certificate or factory accuracy claim is implied.

Run from the profile root with Python 3.11+ and C++17 g++:

```sh
python3 experiments/dimensional-inspection/calibration.py
python3 experiments/dimensional-inspection/calibration.py --check
python3 -m unittest discover -s experiments/dimensional-inspection -p test_calibration.py -v
```

The first command compiles the actual C++ source into owned temporary storage and prints [complete checked output](calibration-output.json). `--check` regenerates the study and compares complete serialized evidence; it never overwrites the saved file. Paths resolve from the script, not the caller directory. No package, model or network access is needed.

## Protocol and observed results

Pitch interval: **3/8 to 5/8 mm/cell**, nominal **1/2**, a deliberately chosen synthetic ±25% range. Expected X/Y extents and a shared symmetric absolute tolerance are varied across four cases. The CLI is called at both endpoints and nominal pitch: **12 real process cases**. Every complete measurement, Boolean, exit status and empty stderr is checked against a separately constructed rational oracle. Binary-exact inputs avoid rounding ambiguity at these sampled gates. Original raster and C++ runtime are unchanged.

| Case | Expected X/Y, mm | Tolerance, mm | Low / nominal / high CLI | Ideal interval classification |
| --- | --- | --- | --- | --- |
| robust_pass | 2 / 1.5 | 0.5 | pass / pass / pass | all_pass |
| nominal_pass_sensitive | 2 / 1.5 | 0.25 | fail / pass / fail | sensitive |
| nominal_fail_sensitive | 2.5 / 1.875 | 0 | fail / fail / pass | sensitive |
| robust_fail | 3 / 1.5 | 0.125 | fail / fail / fail | all_fail |

The **ideal** acceptable pitch set is the intersection of `[(expected_x-tolerance)/4, (expected_x+tolerance)/4]` and the corresponding Y interval divided by 3. Exact rational arithmetic gives all_pass when the entire chosen interval is inside that set, all_fail when the intersection is empty, and sensitive otherwise. A null accepted interval means the two axis requirements themselves have no common pitch. These are ideal linear-model labels, not exhaustive execution over all floating-point inputs; arbitrary interior decimal inputs and rounding near a boundary are not tested. The CLI retains its binary-floating-point acceptance rule with no epsilon.

The nominal result alone misses both kinds of sensitivity: a nominal pass can fail at another allowed pitch, while a nominal failure can pass. This finite evidence does not establish which pitch is correct or whether ±25% is realistic. The geometry/459-case study and saved visual are separate, unchanged protocols.

## Controls and limits

Three regression methods check the complete generated report/labels, real portable `--check` with retained caller/fixture bytes and damaged saved evidence, and an actually compiled always-pass C++ mutant rejected by the oracle. False evidence exits nonzero with no success stdout; a timeout is not accepted as success. The candidate suite now contains **25 methods**.

Original synthetic fixtures and code under the profile MIT license; no upstream implementation, external data or client material. Physical calibration, real images, lens/perspective errors, subpixel edges and independent factory evaluation remain pending. Standalone publication/own CI for the existing 26 December target remain separate gates.
