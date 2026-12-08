import logging
import os
import sys

from bots.comum import config, store
from bots.reservo.bot import Reservo


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    try:
        cfg = config.reservo(os.environ)
    except config.ConfigError as exc:
        print(exc, file=sys.stderr)
        return 2
    Reservo(cfg, store.connect(os.path.join(cfg.data_dir, "reservo.db"))).run(cfg.token, log_handler=None)
    return 0


if __name__ == "__main__":
    sys.exit(main())
