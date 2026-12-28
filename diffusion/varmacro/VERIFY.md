# Checking the recorded runs

Run `python -B verify_local.py` with the same environment as README.md. It verifies both original evidence manifests and every local source and generated artifact they cover. It also lists changes since capture in the shared compiler or inference scripts.

At final review, four external dependencies had changed while the calibration study ran. They were `../latent/build.mjs`, `../latent/check.py`, `../latent/infer.py` and `../varphoto/data.py`. The strict `seal.py` reports those differences. The original hashes remain in `E:/Glyphs/Neuron-Research/macro/seal.json`. Rebuilding with current shared dependencies may change the result. The recorded Macro font, tables, trajectories, calibration outputs and local source checksums remain unchanged. This companion has a separate source list so the original seals need no updates.
