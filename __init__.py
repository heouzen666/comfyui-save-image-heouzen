import json
import os
import re
from datetime import datetime
import numpy as np
from PIL import Image
from PIL.PngImagePlugin import PngInfo
import folder_paths

try:
    import piexif
except ImportError:
    piexif = None


def _resolve_date_tokens(prefix: str) -> str:
    """Mengubah token %date:...% menjadi tanggal/waktu asli."""
    now = datetime.now()
    token_map = [
        ("yyyy", "%Y"),
        ("yy", "%y"),
        ("MM", "%m"),
        ("dd", "%d"),
        ("HH", "%H"),
        ("hh", "%H"),
        ("mm", "%M"),
        ("ss", "%S"),
    ]

    def _repl(match):
        fmt = match.group(1)
        for src, dst in token_map:
            fmt = fmt.replace(src, dst)
        return now.strftime(fmt)

    return re.sub(r"%date:([^%]+)%", _repl, prefix)


def _build_exif_bytes(prompt, extra_pnginfo):
    payload = {
        "prompt": prompt,
        "extra_pnginfo": extra_pnginfo,
    }
    raw_json = json.dumps(payload, ensure_ascii=True)

    if piexif is not None:
        exif_dict = {"0th": {}, "Exif": {}, "GPS": {}, "1st": {}, "thumbnail": None}
        # UserComment standar EXIF: prefix ASCII 8-byte + payload JSON ASCII
        user_comment = b"ASCII\x00\x00\x00" + raw_json.encode("ascii", errors="replace")
        exif_dict["Exif"][piexif.ExifIFD.UserComment] = user_comment
        exif_dict["0th"][piexif.ImageIFD.ImageDescription] = raw_json[:2000].encode(
            "ascii", errors="replace"
        )
        exif_dict["0th"][piexif.ImageIFD.Software] = b"ComfyUI - Save Image Heouzen"
        return piexif.dump(exif_dict)

    exif = Image.Image().getexif()
    exif[0x0131] = "ComfyUI - Save Image Heouzen"
    exif[0x010E] = raw_json[:2000]
    exif_ifd = exif.get_ifd(0x8769)
    exif_ifd[0x9286] = b"ASCII\x00\x00\x00" + raw_json.encode("ascii", errors="replace")
    return exif.tobytes()


class SaveImageHeouzen:
    def __init__(self):
        self.output_dir = folder_paths.get_output_directory()
        self.type = "output"
        self.prefix_append = ""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "filename_prefix": ("STRING", {"default": "Heouzen"}),
                "format": (["jpg", "jpeg", "png"], {"default": "jpg"}),
                "jpg_quality": ("INT", {"default": 95, "min": 1, "max": 100, "step": 1}),
                "png_compress_level": ("INT", {"default": 4, "min": 0, "max": 9, "step": 1}),
                "subsampling": (["4:4:4", "4:2:2", "4:2:0"], {"default": "4:4:4"}),
                "optimize": ("BOOLEAN", {"default": True}),
            },
            "hidden": {
                "prompt": "PROMPT",
                "extra_pnginfo": "EXTRA_PNGINFO",
            },
        }

    RETURN_TYPES = ()
    FUNCTION = "save_images"
    OUTPUT_NODE = True
    CATEGORY = "image/save"

    def save_images(
        self,
        images,
        filename_prefix="Heouzen",
        format="jpg",
        jpg_quality=95,
        png_compress_level=4,
        subsampling="4:4:4",
        optimize=True,
        prompt=None,
        extra_pnginfo=None,
    ):
        filename_prefix = _resolve_date_tokens(filename_prefix) + self.prefix_append
        full_output_folder, filename, counter, subfolder, _ = folder_paths.get_save_image_path(
            filename_prefix, self.output_dir, images[0].shape[1], images[0].shape[0]
        )
        os.makedirs(full_output_folder, exist_ok=True)

        ext = format.lower()
        pil_format = "JPEG" if ext in ("jpg", "jpeg") else "PNG"
        subsampling_map = {"4:4:4": 0, "4:2:2": 1, "4:2:0": 2}

        prompt_data = prompt if prompt is not None else {}
        extra_data = extra_pnginfo if extra_pnginfo is not None else {}

        results = []
        for idx, image in enumerate(images):
            arr = np.clip(255.0 * image.cpu().numpy(), 0, 255).astype(np.uint8)
            img = Image.fromarray(arr)

            file_name = f"{filename}_{counter + idx:05d}.{ext}"
            file_path = os.path.join(full_output_folder, file_name)

            if pil_format == "JPEG":
                if img.mode != "RGB":
                    img = img.convert("RGB")
                save_kwargs = {
                    "format": "JPEG",
                    "quality": int(jpg_quality),
                    "optimize": bool(optimize),
                    "subsampling": subsampling_map.get(subsampling, 0),
                }
                try:
                    exif_bytes = _build_exif_bytes(prompt_data, extra_data)
                    if len(exif_bytes) <= 65000:
                        img.save(file_path, exif=exif_bytes, **save_kwargs)
                    else:
                        print("[SaveImageHeouzen] EXIF > 65KB, menyimpan JPEG tanpa metadata.")
                        img.save(file_path, **save_kwargs)
                except Exception as e:
                    print(f"[SaveImageHeouzen] Gagal menyematkan EXIF ({e}), menyimpan tanpa metadata.")
                    img.save(file_path, **save_kwargs)
            else:
                metadata = PngInfo()
                metadata.add_text("prompt", json.dumps(prompt_data, ensure_ascii=True))
                if isinstance(extra_data, dict) and extra_data:
                    for k, v in extra_data.items():
                        metadata.add_text(str(k), json.dumps(v, ensure_ascii=True))
                else:
                    metadata.add_text("extra_pnginfo", "{}")
                img.save(
                    file_path,
                    format="PNG",
                    pnginfo=metadata,
                    compress_level=int(png_compress_level),
                    optimize=bool(optimize),
                )

            results.append({
                "filename": file_name,
                "subfolder": subfolder or "",
                "type": self.type,
            })

        return {"ui": {"images": results}}


NODE_CLASS_MAPPINGS = {
    "SaveImageHeouzen": SaveImageHeouzen,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "SaveImageHeouzen": "Save Image Heouzen",
}

WEB_DIRECTORY = "./web"
