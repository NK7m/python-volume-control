from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL, GUID 
from pycaw.constants import MMDeviceApi # <-- FINAL FIX: Import MMDeviceApi from pycaw.constants
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume, EDataFlow, ERole, ISimpleAudioVolume

# Define the interface GUID for the MMDeviceEnumerator
MMDeviceApi.CLSID_MMDeviceEnumerator = \
    GUID("{BCDE0395-E52F-467C-8E3D-C457F24E68B8}")

# --- Helper Function to Get Audio Interface ---

def get_audio_interface(flow: EDataFlow) -> POINTER(IAudioEndpointVolume):
    """
    Retrieves the IAudioEndpointVolume interface for either the speaker (Output) 
    or microphone (Input) based on the EDataFlow parameter.
    """
    # EDataFlow.eRender for speakers (output), EDataFlow.eCapture for microphone (input)
    devices = AudioUtilities.Get_MMDevice_Manager().GetDefaultAudioEndpoint(flow, ERole.eCommunications)
    
    interface = devices.Activate(
        IAudioEndpointVolume._iid_, CLSCTX_ALL, None
    )
    
    # Cast the interface pointer to the correct type
    return cast(interface, POINTER(IAudioEndpointVolume))

# --- Speaker (Output) Functions ---

def set_speaker_volume_percent(percent: float):
    """Sets the Windows Master Speaker Volume."""
    if not (0 <= percent <= 100):
        print("Volume must be between 0 and 100 percent.")
        return

    try:
        volume = get_audio_interface(EDataFlow.eRender)
        
        min_db, max_db, _ = volume.GetVolumeRange()
        db_level = min_db + (max_db - min_db) * (percent / 100.0)
        
        volume.SetMasterVolumeLevel(db_level, None)
        print(f"✅ Speaker Volume set to {percent}%")
        
    except Exception as e:
        print(f"❌ Error setting speaker volume: {e}")

def get_speaker_volume_percent():
    """Gets the current Windows Master Speaker Volume."""
    try:
        volume = get_audio_interface(EDataFlow.eRender)

        current_db = volume.GetMasterVolumeLevel()
        min_db, max_db, _ = volume.GetVolumeRange()

        percent = (current_db - min_db) / (max_db - min_db) * 100.0
        return round(percent)
        
    except Exception as e:
        print(f"❌ Error getting speaker volume: {e}")
        return -1 

# --- Microphone (Input) Functions ---

def set_mic_volume_percent(percent: float):
    """Sets the Windows Master Microphone Volume."""
    if not (0 <= percent <= 100):
        print("Volume must be between 0 and 100 percent.")
        return
    
    try:
        # Note the use of EDataFlow.eCapture for input devices
        volume = get_audio_interface(EDataFlow.eCapture)
        
        min_db, max_db, _ = volume.GetVolumeRange()
        db_level = min_db + (max_db - min_db) * (percent / 100.0)
        
        volume.SetMasterVolumeLevel(db_level, None)
        print(f"🎤 Microphone Volume set to {percent}%")
        
    except Exception as e:
        print(f"❌ Error setting microphone volume: {e}")

def get_mic_volume_percent():
    """Gets the current Windows Master Microphone Volume."""
    try:
        # Note the use of EDataFlow.eCapture for input devices
        volume = get_audio_interface(EDataFlow.eCapture)

        current_db = volume.GetMasterVolumeLevel()
        min_db, max_db, _ = volume.GetVolumeRange()

        percent = (current_db - min_db) / (max_db - min_db) * 100.0
        return round(percent)
        
    except Exception as e:
        print(f"❌ Error getting microphone volume: {e}")
        return -1

# --- Usage Example ---
if __name__ == "__main__":
    print("--- Starting Volume Control Script ---")
    
    # 1. Speaker Volume Control
    current_speaker_vol = get_speaker_volume_percent()
    if current_speaker_vol != -1:
        print(f"Current Speaker Volume: {current_speaker_vol}%")
        set_speaker_volume_percent(70) # Set to 70%
        print(f"New Speaker Volume: {get_speaker_volume_percent()}%")

    print("--------------------------------------")

    # 2. Microphone Volume Control
    current_mic_vol = get_mic_volume_percent()
    if current_mic_vol != -1:
        print(f"Current Microphone Volume: {current_mic_vol}%")
        set_mic_volume_percent(85) # Set to 85%
        print(f"New Microphone Volume: {get_mic_volume_percent()}%")
        
    print("--- Script Finished ---")
