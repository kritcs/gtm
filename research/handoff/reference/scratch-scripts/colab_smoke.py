import platform, os, numpy, scipy
print("python", platform.python_version(), "| numpy", numpy.__version__, "| scipy", scipy.__version__)
print("cpus", os.cpu_count())