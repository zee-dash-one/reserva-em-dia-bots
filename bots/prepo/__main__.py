import logging
import os
import sys

from bots.comum import config, store
from bots.prepo.bot import Prepo


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    try:
        cfg = config.prepo(os.environ)
    except config.ConfigError as exc:
        print(exc, file=sys.stderr)
        return 2
    Prepo(cfg, store.connect(os.path.join(cfg.data_dir, "prepo.db"))).run(cfg.token, log_handler=None)
    return 0


if __name__ == "__main__":
    sys.exit(main())
