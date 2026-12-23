from correlation_analysis import (
    ReadSignalFile,
    read_eog_template_file,
    direct_normalized_correlation,
    fast_normalized_correlation,
    compute_time_delay,
    classify_eog_signal,
    Compare_Signals,
    plot_correlation,
)


def run_correlation_tests(show_plots=False):
    # Test 1: Direct & Fast Normalized Correlation
    _, x1, p1 = ReadSignalFile("Corr_input signal1.txt")
    _, x2, _ = ReadSignalFile("Corr_input signal2.txt")

    c_idx, c_samp = direct_normalized_correlation(x1, x2, is_periodic=bool(p1))
    print("1) Direct Correlation: ", end="")
    Compare_Signals("CorrOutput.txt", c_idx, c_samp)

    fc_idx, fc_samp = fast_normalized_correlation(x1, x2, is_periodic=bool(p1))
    print("   Fast Correlation:   ", end="")
    Compare_Signals("CorrOutput.txt", fc_idx, fc_samp)

    if show_plots:
        plot_correlation(c_idx, c_samp, title="Normalized Cross-Correlation Output")

    # Test 2: Time Delay Calculation
    _, td1, td_p1 = ReadSignalFile("TD_input signal1.txt")
    _, td2, _ = ReadSignalFile("TD_input signal2.txt")
    fs = 100.0  # From Fs and expected output.txt

    max_lag, time_delay, max_corr = compute_time_delay(td1, td2, fs=fs, is_periodic=bool(td_p1))
    print(f"2) Time Delay: max_lag = {max_lag}, delay = {time_delay} sec (max_corr = {max_corr:.6f})")


    # Test 3: EOG Template Matching Classification
    down_templates = [read_eog_template_file(f"down{i}.txt")[1] for i in [1, 2]]
    up_templates = [read_eog_template_file(f"up{i}.txt")[1] for i in [1, 2, 3, 4, 5]]

    for test_file in ["Test1.txt", "Test2.txt"]:
        _, test_samples = read_eog_template_file(test_file)
        res = classify_eog_signal(
            test_samples,
            class1_templates=down_templates,
            class2_templates=up_templates,
            is_periodic=True,
            remove_dc=True,
        )
        print(
            f"3) {test_file} -> {res['predicted_class']} "
            f"(Avg Down = {res['avg_class1_down']:.4f}, Avg Up = {res['avg_class2_up']:.4f})"
        )


if __name__ == "__main__":
    run_correlation_tests(show_plots=False)