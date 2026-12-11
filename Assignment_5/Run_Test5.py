import os
import sys
from DSP_Assignment_5 import read_time_signal, read_frequency_signal, fourier_transform

base_dir = os.path.dirname(os.path.abspath(__file__))
test_cases_dir = os.path.join(base_dir, "Test Cases")
sys.path.append(test_cases_dir)

from signalcompare import SignalComapreAmplitude, SignalComaprePhaseShift


def test_dft(input_path, expected_output_path):
    indices, samples = read_time_signal(input_path)
    expected_amp, expected_phase = read_frequency_signal(expected_output_path)

    dft_result = fourier_transform('DFT', samples=samples)
    rounded_expected_amp = [round(a, 13) for a in expected_amp]

    amp_passed = SignalComapreAmplitude(rounded_expected_amp, dft_result['amplitudes'])
    phase_passed = SignalComaprePhaseShift(expected_phase, dft_result['phases'])

    if amp_passed and phase_passed:
        print("DFT Test case passed successfully")
    else:
        print("DFT Test case failed")


def test_idft(input_path, expected_samples):
    in_amp, in_phase = read_frequency_signal(input_path)
    idft_result = fourier_transform('IDFT', amplitudes=in_amp, phases=in_phase)

    idft_passed = SignalComapreAmplitude(expected_samples, idft_result['reconstructed_samples'])
    if idft_passed:
        print("IDFT Test case passed successfully")
    else:
        print("IDFT Test case failed")


if __name__ == "__main__":
    dft_folder = os.path.join(test_cases_dir, "IDT")
    if not os.path.exists(dft_folder):
        dft_folder = os.path.join(test_cases_dir, "DFT")

    dft_input_path = os.path.join(dft_folder, "input_Signal_DFT.txt")
    dft_output_path = os.path.join(dft_folder, "Output_Signal_DFT_A,Phase.docx")
    idft_input_path = os.path.join(test_cases_dir, "IDFT", "Input_Signal_IDFT_A,Phase.docx")

    test_dft(dft_input_path, dft_output_path)

    _, original_samples = read_time_signal(dft_input_path)
    test_idft(idft_input_path, original_samples)