"""Public Python interface for private teacher queries. No font shaper here."""
from .model import CLASSES, NULL, OUT, HALF_PI, Net, draw, load as _load, initial_noise, class_id
from .teacher import estimate
__all__=['CLASSES','NULL','OUT','Net','draw','load','initial_noise','class_id','estimate']

def load(path=OUT/'teacher.pt',device='cuda'):
    if str(device).split(':')[0]=='cpu':
        import torch
        # This Windows PyTorch build gives unstable outputs for multithreaded CPU inference.
        torch.set_num_threads(1)
    return _load(path,device=device)
