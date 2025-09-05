import os
from rembg.session_factory import new_session

def download_models():
    print("Downloading AI models for background removal...")
    
    models = ['u2net', 'u2netp', 'u2net_human_seg', 'u2net_cloth_seg']
    
    for model_name in models:
        try:
            print(f"Downloading {model_name} model...")
            session = new_session(model_name)
            print(f"{model_name} model downloaded successfully")
        except Exception as e:
            print(f"failed to download {model_name}: {str(e)}")
    
    print("Model download completed!")

if __name__ == "__main__":
    download_models()