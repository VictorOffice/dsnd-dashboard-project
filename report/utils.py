from pathlib import Path
import pickle

PATH_ROOT = Path(__file__).resolve().parents[1]
PATH_MODEL = PATH_ROOT / "assets" / "model.pkl"

def load_model():
    with open(PATH_MODEL, "rb") as f:
        return pickle.load(f)
