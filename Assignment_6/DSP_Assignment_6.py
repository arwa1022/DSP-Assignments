import math


def direct_correlation(samples1, samples2):
    N = len(samples1)
    if N == 0 or len(samples2) != N:
        raise ValueError("Both signals must be non-empty and of equal length.")

    corr = []
    for j in range(N):
        corr.append(sum(samples1[n] * samples2[(n + j) % N] for n in range(N)) / N)
    return list(range(N)), corr


def normalized_cross_correlation(samples1, samples2):
    indices, corr = direct_correlation(samples1, samples2)
    energy1 = sum(x * x for x in samples1)
    energy2 = sum(y * y for y in samples2)
    denom = math.sqrt(energy1 * energy2) / len(samples1)

    if denom == 0:
        return indices, [0.0] * len(indices)
    return indices, [c / denom for c in corr]


def time_delay_analysis(samples1, samples2, fs):
    if fs <= 0:
        raise ValueError("Sampling frequency must be positive.")
    indices, corr = normalized_cross_correlation(samples1, samples2)
    abs_corr = [abs(c) for c in corr]
    max_corr = max(abs_corr)
    max_lag = indices[abs_corr.index(max_corr)]
    return {
        "indices": indices,
        "correlation": corr,
        "max_lag": max_lag,
        "max_corr": max_corr,
        "time_delay": max_lag / float(fs),
    }


def remove_mean(samples):
    if not samples:
        raise ValueError("Signal must not be empty.")
    mean = sum(samples) / len(samples)
    return [x - mean for x in samples]


def template_matching(test_samples, class1_templates, class2_templates):
    if not class1_templates or not class2_templates:
        raise ValueError("Upload at least one template for each class.")

    # Remove the DC offset before comparing the EOG signal shapes.
    test = remove_mean(test_samples)

    def score(template):
        return max(normalized_cross_correlation(test, remove_mean(template))[1])

    c1_scores = [score(t) for t in class1_templates]
    c2_scores = [score(t) for t in class2_templates]
    avg_c1 = sum(c1_scores) / len(c1_scores)
    avg_c2 = sum(c2_scores) / len(c2_scores)
    predicted_class = "Class 1 (Down Movement)" if avg_c1 >= avg_c2 else "Class 2 (Up Movement)"

    return {
        "predicted_class": predicted_class,
        "class1_avg": avg_c1,
        "class2_avg": avg_c2,
        "class1_scores": c1_scores,
        "class2_scores": c2_scores,
    }
