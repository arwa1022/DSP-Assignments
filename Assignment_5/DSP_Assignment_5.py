import math
from docx import Document


# reads time-domain signal files (.txt) containing (index, sample) pairs
def read_time_signal(file_name):
    expected_indices = []
    expected_samples = []
    with open(file_name, 'r') as f:
        line = f.readline() # reads signal type (0 = time domain)
        line = f.readline() # reads is_periodic
        line = f.readline() # reads N
        line = f.readline() # read the index and value
        while line:
            L = line.strip()
            if len(L.split()) == 2:
                L = line.split()
                V1 = int(L[0])
                V2 = float(L[1])
                expected_indices.append(V1)
                expected_samples.append(V2)
                line = f.readline()
            else:
                break
    return expected_indices, expected_samples


# helper function to open .docx (or .txt) files and return their lines as a list
def read_lines_from_file(file_name):
    if file_name.endswith('.docx'):
        doc = Document(file_name)
        return [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    else:
        with open(file_name, 'r') as f:
            return [line.strip() for line in f if line.strip()]


# extracts amplitudes and phases from the frequency-domain lines list
def read_frequency_signal(file_name):
    lines = read_lines_from_file(file_name)
    amplitudes = []
    phases = []

    # skips 3 header lines and strips trailing 'f'
    for line in lines[3:]:
        parts = line.split()
        if len(parts) == 2:
            amp = float(parts[0].rstrip('fF'))
            phase = float(parts[1].rstrip('fF'))
            amplitudes.append(amp)
            phases.append(phase)

    return amplitudes, phases


# converts polar form (amplitude, phase) into Cartesian form (real, imaginary) for IDFT
def polar_to_cartesian(amplitudes, phases):
    real_parts = []
    imag_parts = []
    for i in range(len(amplitudes)):
        real_val = amplitudes[i] * math.cos(phases[i]) # a = A * cos(phi) real part
        imag_val = amplitudes[i] * math.sin(phases[i]) # b = A * sin(phi) imag part
        real_parts.append(real_val)
        imag_parts.append(imag_val)
    return real_parts, imag_parts


# calculates the magnitude (amplitude) of a complex number using sqrt(real^2 + imag^2) for DFT
# cartesian to polar (real, imag) -> amplitude
def calculate_amplitude(real_part, imag_part):
    amplitude = math.sqrt(math.pow(real_part, 2) + math.pow(imag_part, 2))
    return amplitude


# calculates the phase angle in radians of a complex number using atan2(imag, real) for DFT
# cartesian to polar (real, imag) -> phase
def calculate_phase(real_part, imag_part):
    phase = math.atan2(imag_part, real_part) # tan
    return phase


# computes DFT or IDFT in one unified function depending on choice_type ('DFT' or 'IDFT')
def fourier_transform(choice_type, samples=None, amplitudes=None, phases=None):
    # set inputs, exponent sign, and scale factor based on transform direction
    if choice_type == 'DFT':
        N = len(samples)
        input_real = samples
        input_imag = [0.0] * N
        sign = -1 # e^(-j * theta)
        scale = 1.0
    elif choice_type == 'IDFT':
        N = len(amplitudes)
        input_real, input_imag = polar_to_cartesian(amplitudes, phases)
        sign = 1 # e^(+j * theta)
        scale = 1.0 / N
    else:
        raise ValueError("choice_type must be 'DFT' or 'IDFT'")

    output_amplitudes = []
    output_phases = []
    reconstructed_samples = []

    # outer loop over output index k (frequency bin for DFT, time index for IDFT)
    for k in range(N):
        sum_real = 0.0
        sum_imag = 0.0

        # inner loop summing contributions of all N input elements
        for n in range(N):
            # 
            angle = (2 * math.pi * k * n) / N # theta
            cos_val = math.cos(angle) 
            sin_val = sign * math.sin(angle)

            # complex multiplication: (a + jb) * (c + jd) = (ac - bd) + j(ad + bc)
            sum_real += (input_real[n] * cos_val) - (input_imag[n] * sin_val)
            sum_imag += (input_real[n] * sin_val) + (input_imag[n] * cos_val)

        final_real = sum_real * scale
        final_imag = sum_imag * scale

        # convert complex result to (amplitude, phase) for DFT or keep real part for IDFT
        if choice_type == 'DFT':
            amplitude = calculate_amplitude(final_real, final_imag)
            phase = calculate_phase(final_real, final_imag)
            output_amplitudes.append(round(amplitude, 13))
            output_phases.append(round(phase, 14))
        elif choice_type == 'IDFT':
            reconstructed_samples.append(round(final_real, 5))

    if choice_type == 'DFT':
        return {
            'amplitudes': output_amplitudes,
            'phases': output_phases
        }
    elif choice_type == 'IDFT':
        return {
            'reconstructed_samples': reconstructed_samples
        }