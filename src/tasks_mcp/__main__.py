import logging
import sys

from .server import create_server


def main() -> None:
    # stdout carries the protocol, so logs go to stderr only.
    logging.basicConfig(stream=sys.stderr, level=logging.INFO)
    create_server().run()


if __name__ == "__main__":
    main()
