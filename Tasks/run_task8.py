import os
from fir_filtering import (
    ReadSignalFile,
    read_filter_specifications,
    design_fir_filter,
    convolution,
    fast_convolution,
    save_signal_file,
    Compare_Signals,
    plot_signal,
)


def run_fir_testcases(base_dir="FIR test cases", show_plots=False):
    for tc in sorted(os.listdir(base_dir)):
        tc_dir = os.path.join(base_dir, tc)
        if not os.path.isdir(tc_dir):
            continue

        specs = read_filter_specifications(os.path.join(tc_dir, "Filter Specifications.txt"))
        h_indices, h_samples = design_fir_filter(
            filter_type=specs["FilterType"],
            fs=float(specs["FS"]),
            stop_band_attenuation=float(specs["StopBandAttenuation"]),
            transition_band=float(specs["TransitionBand"]),
            fc=float(specs["FC"]) if "FC" in specs else None,
            f1=float(specs["F1"]) if "F1" in specs else None,
            f2=float(specs["F2"]) if "F2" in specs else None,
        )

        # Save computed coefficients to text file as required
        save_signal_file(os.path.join(tc_dir, "Generated_Coefficients.txt"), h_indices, h_samples)

        files = os.listdir(tc_dir)
        if "ecg400.txt" in files:
            x_indices, x_samples = ReadSignalFile(os.path.join(tc_dir, "ecg400.txt"))
            expected_file = [f for f in files if f.startswith("ecg_")][0]
            expected_path = os.path.join(tc_dir, expected_file)

            print(f"{tc} ({specs['FilterType']} - Direct): ", end="")
            y_dir_idx, y_dir_samp = convolution(h_indices, h_samples, x_indices, x_samples)
            Compare_Signals(expected_path, y_dir_idx, y_dir_samp)

            print(f"{tc} ({specs['FilterType']} - Fast):   ", end="")
            y_fast_idx, y_fast_samp = fast_convolution(h_indices, h_samples, x_indices, x_samples)
            Compare_Signals(expected_path, y_fast_idx, y_fast_samp)

            if show_plots:
                plot_signal(y_dir_idx, y_dir_samp, title=f"{tc} - {specs['FilterType']} Filtered ECG")
        else:
            expected_file = [f for f in files if "Coefficients" in f and not f.startswith("Generated_")][0]
            expected_path = os.path.join(tc_dir, expected_file)

            print(f"{tc} ({specs['FilterType']} - Coeffs): ", end="")
            Compare_Signals(expected_path, h_indices, h_samples)


if __name__ == "__main__":
    run_fir_testcases(base_dir="FIR test cases", show_plots=False)