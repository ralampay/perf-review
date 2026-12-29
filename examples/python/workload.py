"""Sum squared offsets in a dense range."""

import os
import sys


def eager(size):
    squares = [i * i for i in range(size)]
    return sum(squares)


def streaming(size):
    return sum(i * i for i in range(size))


if __name__ == "__main__":
    size = int(os.environ.get("PERF_SIZE", "1000"))
    print({"eager": eager, "streaming": streaming}[sys.argv[1]](size))
