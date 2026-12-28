// UI-only deterministic seed expansion. No model or tile data is read here.
export function makeTape(seed, structural = false) {
  if (!Number.isInteger(seed) || seed < 0 || seed > 999999999) throw Error('Seed must be an integer from 0 to 999999999')
  const alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'
  let x = (seed ^ 0xa5366b4d) >>> 0
  function draw() {
    x ^= x << 13
    x ^= x >>> 17
    x ^= x << 5
    return x >>> 27
  }
  for (let i = 0; i < 4; i++) draw()
  const first = draw()
  let s = alphabet[structural ? seed & 31 : first]
  for (let i = 0; i < 3072; i++) s += alphabet[draw()]
  return s
}

export function lineFor(prompt, seed, structural = false) {
  return prompt + '|' + makeTape(seed, structural) + '.'
}
