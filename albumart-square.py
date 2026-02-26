import os
from mutagen.id3 import ID3, APIC, error
from PIL import Image
from io import BytesIO

def center_crop_square(im):
    width, height = im.size
    size = min(width, height)
    left = (width - size) // 2
    top = (height - size) // 2
    right = left + size
    bottom = top + size
    return im.crop((left, top, right, bottom))

def fix_album_art(folder):
    for file in os.listdir(folder):
        if not file.lower().endswith(".mp3"):
            continue

        path = os.path.join(folder, file)
        print(f"\n=== {file} ===")

        try:
            audio = ID3(path)
        except error:
            print("ID3 タグなし、スキップ")
            continue

        apic_frames = [f for f in audio.values() if isinstance(f, APIC)]
        if not apic_frames:
            print("アルバムアートなし、スキップ")
            continue

        apic = apic_frames[0]

        try:
            img = Image.open(BytesIO(apic.data))
        except Exception as e:
            print(f"画像読み込み失敗: {e}")
            continue

        # 中央トリミングで正方形化
        square_img = center_crop_square(img)

        # JPEG に変換（透明なし）
        rgb_img = square_img.convert("RGB")
        output = BytesIO()
        rgb_img.save(output, format="JPEG")
        new_data = output.getvalue()

        # APIC を更新
        audio.delall("APIC")
        audio.add(APIC(
            encoding=3,
            mime="image/jpeg",
            type=3,
            desc="Cover",
            data=new_data
        ))

        audio.save(v2_version=3)
        print("→ 正方形アルバムアートに変換完了")

# 処理対象フォルダ（コピーされた一時ファイル群）
folder = r"C:\youtube\その3"
fix_album_art(folder)