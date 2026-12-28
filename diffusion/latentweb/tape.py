"""Seed contract for the Latent browser lab. No inference."""
from hashlib import sha256

def tape(seed: int, structural: bool=False) -> str:
    if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed <= 999_999_999:
        raise ValueError('Seed must be an integer from 0 to 999999999')
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'
    state = seed ^ 0xa5366b4d
    def draw():
        nonlocal state
        state ^= (state << 13) & 0xffffffff
        state ^= state >> 17
        state ^= (state << 5) & 0xffffffff
        return state >> 27
    for _ in range(4):
        draw()
    digits = [draw() for _ in range(3073)]
    if structural:
        digits[0] = seed & 31
    return ''.join(alphabet[n] for n in digits)

def line(prompt: str, seed: int, structural: bool=False) -> str:
    return prompt + '|' + tape(seed, structural) + '.'

if __name__ == '__main__':
    for flag in (False, True):
        for seed in (0, 1, 5218, 999999999):
            data = tape(seed, flag)
            print(flag, seed, data[:16], sha256(data.encode()).hexdigest())
