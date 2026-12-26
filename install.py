import importlib.util
import subprocess
import sys

# Mapping: nama module untuk dicek -> nama package di pip
REQUIRED_PACKAGES = {
    "PIL": "pillow",
    "numpy": "numpy",
    "piexif": "piexif",
}


def is_installed(module_name: str) -> bool:
  return importlib.util.find_spec(module_name) is not None


def main():
  missing = [
      pip_name
      for mod_name, pip_name in REQUIRED_PACKAGES.items()
      if not is_installed(mod_name)
  ]

  if not missing:
    print(
        "[SaveImageHeouzen] Semua dependency sudah terinstall. Skip instalasi."
    )
    return

  print(f"[SaveImageHeouzen] Menginstall dependency yang kurang: {missing}")
  subprocess.check_call([sys.executable, "-m", "pip", "install", *missing])
  print("[SaveImageHeouzen] Instalasi selesai.")


if __name__ == "__main__":
  main()
