import subprocess


def demo():
    word = "test"
    subprocess.run(f"echo {word}", shell=True, check=False)
