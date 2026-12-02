"""Make the org map's pictures: one small image per repository (from its own README where it has one), the version
pictures and the hero. Stills -> JPEG 720 px wide; animated GIFs -> animated WebP 360 px wide."""
import io
import subprocess
from pathlib import Path

from PIL import Image, ImageSequence

H = Path(__file__).resolve().parent.parent.parent  # the folder that holds every Dropbear repository
OUT = Path(__file__).resolve().parent.parent / "img"
OUT.mkdir(exist_ok=True)

SRC = {
    "hero": "dropbear_media/renders/dropbear_v2_mk16_apex_front.jpg",
    "v1": "dropbear_media/renders/earlier/dropbear_promo_2025.png",
    "v1_1": "dropbear_media/photos/dropbear_lab.jpeg",
    "v2": "dropbear_media/renders/dropbear_v2_motor_map.jpg",
    "Dropbear": "dropbear_media/renders/dropbear_v2_mk16_apex_front.jpg",
    "dropbear_docs": "dropbear_docs/docs/03-assembly/img/040_parts.jpg",
    "dropbear_hardware": "dropbear_hardware/Images/v2/motors_front.jpg",
    "dropbear_cad": "dropbear_cad/docs/images/review/fit_knee.jpg",
    "dropbear_carapace": "dropbear_carapace/versions/lineup_hero.jpg",
    "dropbear_printables": "dropbear_printables/v2/sheet_printed.jpg",
    "Dropbear-Neck-Assembly": "Dropbear/CAD_Files/Assembly/Head/EXTERNAL_ASSEMBLY/IMAGES/corner.PNG",
    "dropbear_crane": "dropbear_crane/docs/images/crane_9ft.jpg",
    "myactuator-can": "myactuator-can/myactuator_rmd_ros-main/myactuator_rmd_description/media/X8ProV2.png",
    "dropbear_actuators": "dropbear_actuators/docs/images/torque_speed_legs.jpg",
    "dropbear_mjcf": "dropbear_mjcf/serial/dropbear_v2.png",
    "dropbear_rviz": "dropbear_rviz/Images/msrdc_nIUTVaCnMo.png",
    "hyperspawn_isaacstack": "hyperspawn_isaacstack/poster.png",
    "dropbear_isaac": "dropbear_isaac/media/gallery/images/dropbear_isaac_lab.png",
    "dropbear_rl": "dropbear_rl/media/gallery/images/dropbear_isaaclab.png",
    "dropbear-wbc": "dropbear-wbc/docs/media/deployable_walk.jpg",
    "dropbear_motions": "dropbear_motions/docs/gifs/jumping_jacks_slow.gif",
    "dropbear-locomotion": "dropbear-locomotion/media/dropbear_train_live_domain_randomization.png",
    "dropbear-research": "dropbear-research/media/stage65b_obstacle_training_metrics.png",
    "dropbear_control": "dropbear_control/docs/images/dropbear-control-walking.png",
    "dropbear_teleop": "dropbear_teleop/docs/images/look_carapace.jpg",
    "dropbear_testing": "dropbear_testing/docs/images/s8_push_final.png",
    "llm-control": "llm-control/docs/live_text_demo.gif",
    "dropbear_media": "dropbear_media/photos/dropbear_lab.jpeg",
    "dropbear_blender": "dropbear_blender/previews/DB_Walk.gif",
}


def flat(im):
    im = im.convert("RGBA")
    bg = Image.new("RGB", im.size, (16, 17, 20))
    bg.paste(im, mask=im.split()[3])
    return bg


for key, rel in SRC.items():
    p = H / rel
    if p.is_file():
        im = Image.open(p)
    else:  # sparse checkouts: read the file from the repository's HEAD
        repo, inner = rel.split("/", 1)
        r = subprocess.run(["git", "-C", str(H / repo), "show", f"HEAD:{inner}"], capture_output=True)
        if r.returncode != 0:
            print("MISSING", key, p)
            continue
        im = Image.open(io.BytesIO(r.stdout))
    if getattr(im, "is_animated", False):
        w = 360
        frames, durs = [], []
        for i, fr in enumerate(ImageSequence.Iterator(im)):
            if i % 2:
                continue
            f = flat(fr)
            f = f.resize((w, round(f.height * w / f.width)), Image.LANCZOS)
            frames.append(f)
            durs.append(2 * fr.info.get("duration", 40))
        q = OUT / f"{key}.webp"
        frames[0].save(q, save_all=True, append_images=frames[1:], duration=durs, loop=0, quality=70, method=4)
    else:
        f = flat(im)
        w = 1400 if key == "hero" else 720
        if f.width > w:
            f = f.resize((w, round(f.height * w / f.width)), Image.LANCZOS)
        q = OUT / f"{key}.jpg"
        f.save(q, quality=80, optimize=True, progressive=True)
    print(key.ljust(24), q.name, f"{q.stat().st_size / 1e3:.0f} kB", Image.open(q).size)
print("total", sum(x.stat().st_size for x in OUT.iterdir()) / 1e6, "MB")
