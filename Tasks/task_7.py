import math
import cmath
import matplotlib.pyplot as plt


# 1. File I/O & Signal Comparison
def ReadSignalFile(file_name):
    expected_indices = []
    expected_samples = []
    is_periodic = 0
    with open(file_name, 'r') as f:
        sig_type = int(f.readline().strip())
        is_periodic = int(f.readline().strip())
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
    return expected_indices, expected_samples, is_periodic


def read_eog_template_file(file_name):
    samples = []
    with open(file_name, 'r') as f:
        for line in f:
            L = line.strip()
            if L:
                samples.append(float(L))
    indices = list(range(len(samples)))
    return indices, samples


def Compare_Signals(file_name, Your_indices, Your_samples):
    expected_indices = []
    expected_samples = []
    with open(file_name, 'r') as f:
        line = f.readline()
        line = f.readline()
        line = f.readline()
        line = f.readline()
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
        print("Correlation Test case failed, your signal has different length from the expected one")
        return

    for i in range(len(Your_indices)):
        if Your_indices[i] != expected_indices[i]:
            print("Correlation Test case failed, your signal has different indices from the expected one")
            return

    for i in range(len(expected_samples)):
        if abs(Your_samples[i] - expected_samples[i]) < 0.01:
            continue
        else:
            print("Correlation Test case failed, your signal has different values from the expected one")
            return

    print("Correlation Test case passed successfully")



# 2. Direct & Fast Normalized Cross-Correlation
def calculate_normalization_denominator(x1_samples, x2_samples):
    sum_sq_1 = sum(x * x for x in x1_samples)
    sum_sq_2 = sum(x * x for x in x2_samples)
    return math.sqrt(sum_sq_1 * sum_sq_2)


def direct_normalized_correlation(x1_samples, x2_samples, is_periodic=True):
    N = len(x1_samples)
    M = len(x2_samples)
    denom = calculate_normalization_denominator(x1_samples, x2_samples)

    if is_periodic:
        if N != M:
            max_len = max(N, M)
            x1_samples = x1_samples + [0.0] * (max_len - N)
            x2_samples = x2_samples + [0.0] * (max_len - M)
            N = max_len
        num_lags = N
    else:
        num_lags = N if N == M else (N + M - 1)

    corr_indices = []
    corr_samples = []

    for j in range(num_lags):
        total = 0.0
        for n in range(N):
            if is_periodic:
                total += x1_samples[n] * x2_samples[(n + j) % N]
            else:
                if n + j < M:
                    total += x1_samples[n] * x2_samples[n + j]

        corr_indices.append(j)
        corr_samples.append(total / denom if denom != 0 else 0.0)

    return corr_indices, corr_samples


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


def fast_normalized_correlation(x1_samples, x2_samples, is_periodic=True):
    N = len(x1_samples)
    M = len(x2_samples)
    denom = calculate_normalization_denominator(x1_samples, x2_samples)

    if is_periodic:
        L = max(N, M)
    else:
        L = N if N == M else (N + M - 1)

    x1_padded = x1_samples + [0.0] * (L - N)
    x2_padded = x2_samples + [0.0] * (L - M)

    X1 = dft(x1_padded)
    X2 = dft(x2_padded)

    # R12[k] = X1*[k] * X2[k]
    R12 = [X1[k].conjugate() * X2[k] for k in range(L)]
    r12 = idft(R12)

    corr_indices = list(range(L))
    corr_samples = [val / denom if denom != 0 else 0.0 for val in r12]
    return corr_indices, corr_samples


# 3. Time Delay Analysis
def compute_time_delay(x1_samples, x2_samples, fs, is_periodic=True):
    corr_indices, corr_samples = direct_normalized_correlation(
        x1_samples, x2_samples, is_periodic=is_periodic
    )

    max_corr = corr_samples[0]
    max_lag = corr_indices[0]
    for idx, val in zip(corr_indices, corr_samples):
        if abs(val) > abs(max_corr):
            max_corr = val
            max_lag = idx

    time_delay = max_lag / fs
    return max_lag, time_delay, max_corr



# 4. Template Matching Classification (EOG)
def subtract_dc_offset(samples):
    mean_val = sum(samples) / len(samples)
    return [x - mean_val for x in samples]


def classify_eog_signal(test_samples, class1_templates, class2_templates, is_periodic=True, remove_dc=True):
    if remove_dc:
        test_proc = subtract_dc_offset(test_samples)
        c1_proc = [subtract_dc_offset(t) for t in class1_templates]
        c2_proc = [subtract_dc_offset(t) for t in class2_templates]
    else:
        test_proc = test_samples
        c1_proc = class1_templates
        c2_proc = class2_templates

    class1_max_corrs = []
    for template in c1_proc:
        _, corr_vals = direct_normalized_correlation(test_proc, template, is_periodic=is_periodic)
        class1_max_corrs.append(max(corr_vals))

    class2_max_corrs = []
    for template in c2_proc:
        _, corr_vals = direct_normalized_correlation(test_proc, template, is_periodic=is_periodic)
        class2_max_corrs.append(max(corr_vals))

    avg_class1 = sum(class1_max_corrs) / len(class1_max_corrs)
    avg_class2 = sum(class2_max_corrs) / len(class2_max_corrs)

    predicted_class = "Class 1 (Down Movement)" if avg_class1 > avg_class2 else "Class 2 (Up Movement)"
    return {
        "predicted_class": predicted_class,
        "avg_class1_down": avg_class1,
        "avg_class2_up": avg_class2,
        "class1_max_corrs": class1_max_corrs,
        "class2_max_corrs": class2_max_corrs,
    }


# 5. Plotting Helper
def plot_correlation(indices, samples, title="Normalized Cross-Correlation"):
    plt.figure(figsize=(10, 4))
    plt.stem(indices, samples)
    plt.title(title)
    plt.xlabel("Lag (j)")
    plt.ylabel("Normalized Correlation")
    plt.grid(True)
    plt.tight_layout()
    plt.show()