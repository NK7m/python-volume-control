import subprocess
import re
import sys
import os

# --- Constants for common ALSA control names ---
# Adjust these if your system uses different names (e.g., 'Speaker' or 'Mic')
SPEAKER_CONTROL = "Master"
MIC_CONTROL = "Capture" 

def run_amixer_command(command: list) -> str:
    """
    Executes an amixer command and returns the standard output.
    Handles common errors like 'amixer' not being found.
    """
    # We explicitly look for the amixer executable.
    if not os.path.exists("/usr/bin/amixer") and not os.path.exists("/bin/amixer"):
        print("FATAL ERROR: 'amixer' command not found. Please install 'alsa-utils'.")
        sys.exit(1)
        
    try:
        # check=True will raise an exception on non-zero exit codes (command failure)
        result = subprocess.run(
            command, 
            capture_output=True, 
            text=True, 
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error executing amixer for command: {' '.join(command)}")
        print(f"Stderr: {e.stderr.strip()}")
        # Check 'amixer scontrols' to find available control names.
        print(f"Hint: Run 'amixer scontrols' to check your available controls.")
        return ""
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return ""

def set_volume_percent(control_name: str, percent: int):
    """Sets the volume for a specified ALSA control (e.g., Master, Capture)."""
    if not (0 <= percent <= 100):
        print("Volume percentage must be between 0 and 100.")
        return

    # Command: amixer sset <control> <percent>%
    command = ["amixer", "sset", control_name, f"{percent}%"]
    output = run_amixer_command(command)
    
    if output:
        print(f"✅ Volume for '{control_name}' set to {percent}%.")

def get_volume_percent(control_name: str) -> int:
    """Gets the current volume percentage for a specified ALSA control."""
    # Command: amixer sget <control>
    command = ["amixer", "sget", control_name]
    output = run_amixer_command(command)

    if not output:
        return -1

    # Regular expression to find the percentage inside brackets, e.g., [75%]
    # This pattern is highly reliable for amixer output.
    match = re.search(r'\[(\d+)%\]', output)
    
    if match:
        return int(match.group(1))
    else:
        print(f"Warning: Could not parse volume percentage for '{control_name}'. Check amixer output.")
        return -1

# --- Specific Speaker/Mic Functions ---

def get_speaker_volume() -> int:
    """Gets the master speaker (output) volume."""
    return get_volume_percent(SPEAKER_CONTROL)

def set_speaker_volume(percent: int):
    """Sets the master speaker (output) volume."""
    set_volume_percent(SPEAKER_CONTROL, percent)

def get_mic_volume() -> int:
    """Gets the microphone (input) volume."""
    return get_volume_percent(MIC_CONTROL)

def set_mic_volume(percent: int):
    """Sets the microphone (input) volume."""
    set_volume_percent(MIC_CONTROL, percent)


# --- Usage Example ---
if __name__ == "__main__":
    print("--- Linux Volume Control System via amixer ---")
    
    # 1. Speaker Control Example (Output)
    current_spk_vol = get_speaker_volume()
    if current_spk_vol != -1:
        print(f"\n🎧 Current Speaker Volume ({SPEAKER_CONTROL}): {current_spk_vol}%")
        
        target_spk_vol = 70
        print(f"Setting Speaker Volume to {target_spk_vol}%...")
        set_speaker_volume(target_spk_vol)
        print(f"New Speaker Volume: {get_speaker_volume()}%")

    print("\n" + "="*40 + "\n")
    
    # 2. Microphone Control Example (Input)
    current_mic_vol = get_mic_volume()
    if current_mic_vol != -1:
        print(f"🎙️ Current Microphone Volume ({MIC_CONTROL}): {current_mic_vol}%")
        
        target_mic_vol = 85
        print(f"Setting Microphone Volume to {target_mic_vol}%...")
        set_mic_volume(target_mic_vol)
        print(f"New Microphone Volume: {get_mic_volume()}%")
        
    print("\n--- Script Finished ---")
