"""Export contact class arrays directly in family/fit.mjs A() convention."""

import contact as c
import numpy as np
from evaluate import check_freeze


def main():
    reg = check_freeze()["predictions_from"]["standing"]
    locked = c.load("predictions.json")["standing"]
    for file, sig in c.load("predictions.lock").items():
        assert c.digest(c.HERE / file) == sig
    table = {}
    for split in ("train", "test"):
        for name, rows in c.rows(split, ("standing",)).items():
            predicted = c.predict(reg, c.features(c.alpha(rows["standing"])))
            transform = c.transform(predicted, reg["target"])
            if split == "test":
                np.testing.assert_allclose(
                    transform, locked[name]["transform"], atol=1e-12, rtol=0
                )
            table[name] = transform.round(10)
    assert len(table) == 16
    c.save("riders.json", dict(sorted(table.items())))
    print(len(table), "actor transforms", c.digest(c.HERE / "riders.json"))


if __name__ == "__main__":
    main()
