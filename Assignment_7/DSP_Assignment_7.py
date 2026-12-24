import math


def read_filter_specifications(text):
    specs = {}
    for line in text.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            specs[key.strip()] = value.strip()
    return specs


def design_fir(filter_type, fs, attenuation, transition_band, f1, f2=None):
    filter_type = filter_type.strip().lower().replace("-", " ")
    if filter_type not in ("low pass", "high pass", "band pass", "band stop"):
        raise ValueError("Unknown filter type.")
    if fs <= 0 or transition_band <= 0 or attenuation < 0:
        raise ValueError("Enter positive frequencies and non-negative attenuation.")

    # Select the smallest window that meets the requested attenuation.
    if attenuation <= 21:
        window, factor = "Rectangular", 0.9
    elif attenuation <= 44:
        window, factor = "Hanning", 3.1
    elif attenuation <= 53:
        window, factor = "Hamming", 3.3
    elif attenuation <= 74:
        window, factor = "Blackman", 5.5
    else:
        raise ValueError("The lab windows support attenuation up to 74 dB.")

    N = math.ceil(factor * fs / transition_band)
    if N % 2 == 0:
        N += 1

    if filter_type.startswith("band") and (f2 is None or not 0 < f1 < f2 < fs / 2):
        raise ValueError("Enter ordered band edges between 0 and Fs/2.")
    if not 0 < f1 < fs / 2:
        raise ValueError("Cutoff frequency must be between 0 and Fs/2.")

    # Adjust cutoff frequencies by half the transition band, then normalize.
    half = transition_band / 2
    if filter_type == "low pass":
        fc1 = (f1 + half) / fs
    elif filter_type == "high pass":
        fc1 = (f1 - half) / fs
    elif filter_type == "band pass":
        fc1, fc2 = (f1 - half) / fs, (f2 + half) / fs
    else:
        fc1, fc2 = (f1 + half) / fs, (f2 - half) / fs

    if not 0 < fc1 < 0.5:
        raise ValueError("Adjusted cutoff must be between 0 and Fs/2.")
    if filter_type.startswith("band") and not fc1 < fc2 < 0.5:
        raise ValueError("Adjusted band edges must be ordered and below Fs/2.")

    def low_pass(fc, n):
        return 2 * fc if n == 0 else math.sin(2 * math.pi * fc * n) / (math.pi * n)

    indices = list(range(-(N // 2), N // 2 + 1))
    coefficients = []
    for n in indices:
        # Ideal impulse response hd(n).
        if filter_type == "low pass":
            hd = low_pass(fc1, n)
        elif filter_type == "high pass":
            hd = int(n == 0) - low_pass(fc1, n)
        elif filter_type == "band pass":
            hd = low_pass(fc2, n) - low_pass(fc1, n)
        else:
            hd = int(n == 0) - low_pass(fc2, n) + low_pass(fc1, n)

        # Centered window w(n), using the formulas in the lab.
        if window == "Rectangular" or N == 1:
            w = 1
        elif window == "Hanning":
            w = 0.5 + 0.5 * math.cos(2 * math.pi * n / N)
        elif window == "Hamming":
            w = 0.54 + 0.46 * math.cos(2 * math.pi * n / N)
        else:
            w = 0.42 + 0.5 * math.cos(2 * math.pi * n / (N - 1)) + 0.08 * math.cos(4 * math.pi * n / (N - 1))

        coefficients.append(hd * w)

    return indices, coefficients, window


def filter_from_specifications(specs):
    return design_fir(
        specs["FilterType"], float(specs["FS"]),
        float(specs["StopBandAttenuation"]), float(specs["TransitionBand"]),
        float(specs.get("FC", specs.get("F1"))),
        float(specs["F2"]) if "F2" in specs else None
    )


def direct_filter(indices, samples, filter_indices, coefficients):
    from Assignment_4.DSP_Assignment_4 import convolution
    return convolution(indices, samples, filter_indices, coefficients)


def fast_filter(indices, samples, filter_indices, coefficients):
    from Assignment_5.DSP_Assignment_5 import fourier_transform

    # Fill any missing input indices with zeros, then zero-pad for linear convolution.
    x_dict = dict(zip(indices, samples))
    x = [x_dict.get(n, 0) for n in range(indices[0], indices[-1] + 1)]
    N = len(x) + len(coefficients) - 1
    x += [0] * (N - len(x))
    h = list(coefficients) + [0] * (N - len(coefficients))

    X = fourier_transform("DFT", samples=x)
    H = fourier_transform("DFT", samples=h)
    # Multiplication in polar form: magnitudes multiply, phases add.
    amplitudes = [a * b for a, b in zip(X["amplitudes"], H["amplitudes"])]
    phases = [a + b for a, b in zip(X["phases"], H["phases"])]
    result = fourier_transform("IDFT", amplitudes=amplitudes, phases=phases)

    start = indices[0] + filter_indices[0]
    return list(range(start, start + N)), result["reconstructed_samples"]
