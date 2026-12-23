import math
import cmath
import matplotlib.pyplot as plt



# 1. File I/O & Signal Comparison
def ReadSignalFile(file_name):
    expected_indices = []
    expected_samples = []
    with open(file_name, 'r') as f:
        line = f.readline()
        line = f.readline()
        line = f.readline()  # reads N
        line = f.readline()  # read the index and value
        while line:
            L = line.strip()
            if len(L.split()) == 2:
                L = L.split()
                V1 = int(L[0])
                V2 = float(L[1])
                expected_indices.append(V1)
                expected_samples.append(V2)
                line = f.readline()
            else:
                break
    return expected_indices, expected_samples


def save_signal_file(file_name, indices, samples):
    with open(file_name, 'w') as f:
        f.write("0\n")
        f.write("0\n")
        f.write(f"{len(samples)}\n")
        for idx, val in zip(indices, samples):
            f.write(f"{idx} {val}\n")


def read_filter_specifications(file_name):
    specs = {}
    with open(file_name, 'r') as f:
        for line in f:
            line = line.strip()
            if '=' in line:
                key, value = line.split('=', 1)
                specs[key.strip()] = value.strip()
    return specs


def Compare_Signals(file_name, Your_indices, Your_samples):
    expected_indices = []
    expected_samples = []
    with open(file_name, 'r') as f:
        line = f.readline()
        line = f.readline()
        line = f.readline()  # reads N
        line = f.readline()  # read the index and value
        while line:
            L = line.strip()
            if len(L.split()) == 2:
                L = L.split()
                V1 = int(L[0])
                V2 = float(L[1])
                expected_indices.append(V1)
                expected_samples.append(V2)
                line = f.readline()
            else:
                break

    if (len(expected_samples) != len(Your_samples)) or (len(expected_indices) != len(Your_indices)):
        print("Test case failed, your signal has a different length from the expected one")
        return

    for i in range(len(Your_indices)):
        if Your_indices[i] != expected_indices[i]:
            print("Test case failed, your signal has different indicies from the expected one")
            return

    for i in range(len(expected_samples)):
        if abs(Your_samples[i] - expected_samples[i]) < 0.01:
            continue
        else:
            print("Test case failed, your signal has different values from the expected one")
            return

    print("Test case passed successfully")



# 2. FIR Filter Design Helper Functions
def select_window(stop_band_attenuation):
    if stop_band_attenuation <= 21:
        return "Rectangular", 0.9
    elif stop_band_attenuation <= 44:
        return "Hanning", 3.1
    elif stop_band_attenuation <= 53:
        return "Hamming", 3.3
    elif stop_band_attenuation <= 74:
        return "Blackman", 5.5
    else:
        raise ValueError(f"Unsupported StopBandAttenuation: {stop_band_attenuation}")


def calculate_filter_length(transition_band, fs, transition_width_factor):
    normalized_transition_band = transition_band / fs
    N = math.ceil(transition_width_factor / normalized_transition_band)
    if N % 2 == 0:  # N must be odd
        N += 1
    return N


def adjust_and_normalize_frequencies(filter_type, fs, transition_band, fc=None, f1=None, f2=None):
    half_tb = transition_band / 2.0
    ftype = filter_type.lower()

    if ftype == "low pass":
        fc_norm = (fc + half_tb) / fs
        return fc_norm, None
    elif ftype == "high pass":
        fc_norm = (fc - half_tb) / fs
        return fc_norm, None
    elif ftype == "band pass":
        f1_norm = (f1 - half_tb) / fs
        f2_norm = (f2 + half_tb) / fs
        return f1_norm, f2_norm
    elif ftype == "band stop":
        f1_norm = (f1 + half_tb) / fs
        f2_norm = (f2 - half_tb) / fs
        return f1_norm, f2_norm
    else:
        raise ValueError(f"Unknown FilterType: {filter_type}")


def calculate_ideal_impulse_response(filter_type, indices, freq1, freq2=None):
    hd_samples = []
    ftype = filter_type.lower()

    for n in indices:
        if ftype == "low pass":
            if n == 0:
                hd = 2.0 * freq1
            else:
                wc = 2.0 * math.pi * freq1
                hd = 2.0 * freq1 * math.sin(n * wc) / (n * wc)

        elif ftype == "high pass":
            if n == 0:
                hd = 1.0 - 2.0 * freq1
            else:
                wc = 2.0 * math.pi * freq1
                hd = -2.0 * freq1 * math.sin(n * wc) / (n * wc)

        elif ftype == "band pass":
            if n == 0:
                hd = 2.0 * (freq2 - freq1)
            else:
                w1 = 2.0 * math.pi * freq1
                w2 = 2.0 * math.pi * freq2
                hd = (2.0 * freq2 * math.sin(n * w2) / (n * w2)) - (2.0 * freq1 * math.sin(n * w1) / (n * w1))

        elif ftype == "band stop":
            if n == 0:
                hd = 1.0 - 2.0 * (freq2 - freq1)
            else:
                w1 = 2.0 * math.pi * freq1
                w2 = 2.0 * math.pi * freq2
                hd = (2.0 * freq1 * math.sin(n * w1) / (n * w1)) - (2.0 * freq2 * math.sin(n * w2) / (n * w2))

        hd_samples.append(hd)
    return hd_samples


def calculate_window_values(window_name, indices, N):
    w_samples = []
    for n in indices:
        if window_name == "Rectangular":
            w = 1.0
        elif window_name == "Hanning":
            w = 0.5 + 0.5 * math.cos((2.0 * math.pi * n) / N)
        elif window_name == "Hamming":
            w = 0.54 + 0.46 * math.cos((2.0 * math.pi * n) / N)
        elif window_name == "Blackman":
            w = (
                0.42
                + 0.5 * math.cos((2.0 * math.pi * n) / (N - 1))
                + 0.08 * math.cos((4.0 * math.pi * n) / (N - 1))
            )
        w_samples.append(w)
    return w_samples


def design_fir_filter(filter_type, fs, stop_band_attenuation, transition_band, fc=None, f1=None, f2=None):
    window_name, factor = select_window(stop_band_attenuation)
    N = calculate_filter_length(transition_band, fs, factor)

    half_N = (N - 1) // 2
    h_indices = list(range(-half_N, half_N + 1))

    freq1, freq2 = adjust_and_normalize_frequencies(
        filter_type, fs, transition_band, fc=fc, f1=f1, f2=f2
    )

    hd_samples = calculate_ideal_impulse_response(filter_type, h_indices, freq1, freq2)
    w_samples = calculate_window_values(window_name, h_indices, N)

    # h(n) = hd(n) * w(n)
    h_samples = []
    for i in range(N):
        h_samples.append(hd_samples[i] * w_samples[i])

    return h_indices, h_samples



# 3. Direct Convolution & Fast Filtering (DFT / IDFT)
def convolution(h_indices, h_samples, x_indices, x_samples):
    result_indices = []
    result_samples = []

    min_index = h_indices[0] + x_indices[0]
    max_index = h_indices[-1] + x_indices[-1]

    x_dict = {x_indices[i]: x_samples[i] for i in range(len(x_indices))}

    for n in range(min_index, max_index + 1):
        total = 0
        for i in range(len(h_samples)):
            x_index = n - h_indices[i]
            if x_index in x_dict:
                total += h_samples[i] * x_dict[x_index]

        result_indices.append(n)
        result_samples.append(total)
    return result_indices, result_samples


def dft(samples):
    N = len(samples)
    X = []
    for k in range(N):
        total = 0j
        for n in range(N):
            angle = -2j * math.pi * k * n / N
            total += samples[n] * cmath.exp(angle)
        X.append(total)
    return X


def idft(X):
    N = len(X)
    samples = []
    for n in range(N):
        total = 0j
        for k in range(N):
            angle = 2j * math.pi * k * n / N
            total += X[k] * cmath.exp(angle)
        samples.append((total / N).real)
    return samples


def fast_convolution(h_indices, h_samples, x_indices, x_samples):
    L = len(h_samples) + len(x_samples) - 1

    # Zero-padding to convert circular convolution into linear convolution
    h_padded = h_samples + [0.0] * (L - len(h_samples))
    x_padded = x_samples + [0.0] * (L - len(x_samples))

    H = dft(h_padded)
    X = dft(x_padded)

    # Frequency domain multiplication: Y[k] = H[k] * X[k]
    Y = [H[k] * X[k] for k in range(L)]

    result_samples = idft(Y)
    min_index = h_indices[0] + x_indices[0]
    result_indices = list(range(min_index, min_index + L))

    return result_indices, result_samples



# 4. Plotting Helper
def plot_signal(indices, samples, title="Filtered Signal"):
    plt.figure(figsize=(10, 4))
    plt.plot(indices, samples)
    plt.title(title)
    plt.xlabel("Sample Index (n)")
    plt.ylabel("Amplitude")
    plt.grid(True)
    plt.tight_layout()
    plt.show()