import json, re

COLORS = {
    "Black": "สีดำ", "Blue": "สีน้ำเงิน", "Brown": "สีน้ำตาล",
    "Cyan": "สีฟ้าเขียว", "Gray": "สีเทา", "Green": "สีเขียว",
    "Light Blue": "สีฟ้าอ่อน", "Light Gray": "สีเทาอ่อน",
    "Lime": "สีเขียวมะนาว", "Magenta": "สีแดงม่วง",
    "Orange": "สีส้ม", "Pink": "สีชมพู", "Purple": "สีม่วง",
    "Red": "สีแดง", "White": "สีขาว", "Yellow": "สีเหลือง",
}

WOODS = {
    "Acacia": "อะเคเชีย", "Birch": "เบิร์ช", "Crimson": "ครีมสัน",
    "Dark Oak": "โอ๊คดำ", "Jungle": "ป่าดงดิบ", "Oak": "โอ๊ค",
    "Spruce": "สปรูซ", "Warped": "วาร์ปด์",
}

STONES = {
    "Red Sandstone": "หินทรายแดง",
    "Andesite": "แอนดีไซต์", "Basalt": "บะซอลต์", "Diorite": "ไดโอไรต์",
    "Gneiss": "ไนส์", "Granite": "แกรนิต", "Jade": "หยก",
    "Larvikite": "ลาร์วิไคต์", "Marble": "หินอ่อน", "Sandstone": "หินทราย",
    "Slate": "หินชนวน", "Terracotta": "เทอราคอตตา",
}

STONE_SUFFIXES = {
    "Bricks Pressure Plate": "อิฐ แผ่นกด",
    "Bricks Slab": "อิฐ แผ่นพื้น",
    "Bricks Stairs": "อิฐ บันได",
    "Bricks Wall": "อิฐ กำแพง",
    "Bricks": "อิฐ",
    "Large Bricks Pressure Plate": "อิฐใหญ่ แผ่นกด",
    "Large Bricks Slab": "อิฐใหญ่ แผ่นพื้น",
    "Large Bricks Stairs": "อิฐใหญ่ บันได",
    "Large Bricks Wall": "อิฐใหญ่ กำแพง",
    "Large Bricks": "อิฐใหญ่",
    "Cobblestone Bricks Pressure Plate": "อิฐหินกรวด แผ่นกด",
    "Cobblestone Bricks Slab": "อิฐหินกรวด แผ่นพื้น",
    "Cobblestone Bricks Stairs": "อิฐหินกรวด บันได",
    "Cobblestone Bricks Wall": "อิฐหินกรวด กำแพง",
    "Cobblestone Bricks": "อิฐหินกรวด",
    "Cobblestone Pressure Plate": "หินกรวด แผ่นกด",
    "Cobblestone Slab": "หินกรวด แผ่นพื้น",
    "Cobblestone Stairs": "หินกรวด บันได",
    "Cobblestone Wall": "หินกรวด กำแพง",
    "Cobblestone": "หินกรวด",
    "Ornament Pressure Plate": "ลวดลาย แผ่นกด",
    "Ornament": "ลวดลาย",
    "Paving Stones Pressure Plate": "หินปูพื้น แผ่นกด",
    "Paving Stones Slab": "หินปูพื้น แผ่นพื้น",
    "Paving Stones Stairs": "หินปูพื้น บันได",
    "Paving Stones Wall": "หินปูพื้น กำแพง",
    "Paving Stones": "หินปูพื้น",
    "Paving Pressure Plate": "ปูพื้น แผ่นกด",
    "Paving Slab": "ปูพื้น แผ่นพื้น",
    "Paving Stairs": "ปูพื้น บันได",
    "Paving Wall": "ปูพื้น กำแพง",
    "Paving": "ปูพื้น",
    "Rooftiles Slab": "กระเบื้องหลังคา แผ่นพื้น",
    "Rooftiles Stairs": "กระเบื้องหลังคา บันได",
    "Rooftiles": "กระเบื้องหลังคา",
    "Tiles Pressure Plate": "กระเบื้อง แผ่นกด",
    "Tiles Slab": "กระเบื้อง แผ่นพื้น",
    "Tiles Stairs": "กระเบื้อง บันได",
    "Tiles Wall": "กระเบื้อง กำแพง",
    "Tiles": "กระเบื้อง",
    "Button": "ปุ่มกด",
    "Pressure Plate": "แผ่นกด",
    "Slab": "แผ่นพื้น",
    "Stairs": "บันได",
    "Wall": "กำแพง",
}

def make_stone_name(stone_th, suffix_th):
    # suffix_th may be "อิฐ แผ่นกด" -> reformat as "stone+อิฐ+suffix"
    parts = suffix_th.split(" ")
    if len(parts) == 2:
        return f"{stone_th}{parts[0]}{parts[1]}"
    return f"{stone_th}{suffix_th}"

INDIVIDUAL = {
    "Air duct": "ท่ออากาศ",
    "Beige / Flower Wallpaper": "วอลเปเปอร์สีเบจ/ลายดอกไม้",
    "Beige / Flower Wallpaper With Plinth": "วอลเปเปอร์สีเบจ/ลายดอกไม้พร้อมบัวพื้น",
    "Beige / Flower Wallpaper Slab": "แผ่นพื้นวอลเปเปอร์สีเบจ/ลายดอกไม้",
    "Beige / Flower Wallpaper Stairs": "บันไดวอลเปเปอร์สีเบจ/ลายดอกไม้",
    "Beige Wallpaper": "วอลเปเปอร์สีเบจ",
    "Beige Wallpaper With Plinth": "วอลเปเปอร์สีเบจพร้อมบัวพื้น",
    "Beige Wallpaper Slab": "แผ่นพื้นวอลเปเปอร์สีเบจ",
    "Beige Wallpaper Stairs": "บันไดวอลเปเปอร์สีเบจ",
    "Bolted Iron Beam": "คานเหล็กยึดสลักเกลียว",
    "Bolted Steel Beam": "คานเหล็กกล้ายึดสลักเกลียว",
    "Bulkhead": "ผนังกั้น",
    "Bulkhead Top": "ผนังกั้นด้านบน",
    "Concrete Paving": "บล็อกปูพื้นคอนกรีต",
    "Concrete Paving Pressure Plate": "แผ่นกดปูพื้นคอนกรีต",
    "Concrete Paving Slab": "แผ่นพื้นปูพื้นคอนกรีต",
    "Concrete Paving Stairs": "บันไดปูพื้นคอนกรีต",
    "Concrete Paving Wall": "กำแพงปูพื้นคอนกรีต",
    "Concrete Tiles": "กระเบื้องคอนกรีต",
    "Concrete Tiles Pressure Plate": "แผ่นกดกระเบื้องคอนกรีต",
    "Concrete Tiles Slab": "แผ่นพื้นกระเบื้องคอนกรีต",
    "Concrete Tiles Stairs": "บันไดกระเบื้องคอนกรีต",
    "Concrete Tiles Wall": "กำแพงกระเบื้องคอนกรีต",
    "Damaged Paving": "บล็อกปูพื้นชำรุด",
    "Damaged Paving Pressure Plate": "แผ่นกดปูพื้นชำรุด",
    "Damaged Paving Slab": "แผ่นพื้นปูพื้นชำรุด",
    "Damaged Paving Stairs": "บันไดปูพื้นชำรุด",
    "Damaged Paving Wall": "กำแพงปูพื้นชำรุด",
    "Dark Bricks": "อิฐสีเข้ม",
    "Dark Bricks Pressure Plate": "แผ่นกดอิฐสีเข้ม",
    "Dark Bricks Slab": "แผ่นพื้นอิฐสีเข้ม",
    "Dark Bricks Stairs": "บันไดอิฐสีเข้ม",
    "Dark Bricks Wall": "กำแพงอิฐสีเข้ม",
    "Dark Concrete Paving": "บล็อกปูพื้นคอนกรีตสีเข้ม",
    "Dark Concrete Paving Pressure Plate": "แผ่นกดปูพื้นคอนกรีตสีเข้ม",
    "Dark Concrete Paving Slab": "แผ่นพื้นปูพื้นคอนกรีตสีเข้ม",
    "Dark Concrete Paving Stairs": "บันไดปูพื้นคอนกรีตสีเข้ม",
    "Dark Concrete Paving Wall": "กำแพงปูพื้นคอนกรีตสีเข้ม",
    "Dark Large Bricks": "อิฐใหญ่สีเข้ม",
    "Dark Large Bricks Pressure Plate": "แผ่นกดอิฐใหญ่สีเข้ม",
    "Dark Large Bricks Slab": "แผ่นพื้นอิฐใหญ่สีเข้ม",
    "Dark Large Bricks Stairs": "บันไดอิฐใหญ่สีเข้ม",
    "Dark Large Bricks Wall": "กำแพงอิฐใหญ่สีเข้ม",
    "Dark Metal Floor": "พื้นโลหะสีเข้ม",
    "Dark Metal Pressure Plate": "แผ่นกดโลหะสีเข้ม",
    "Dark Metal Slab": "แผ่นพื้นโลหะสีเข้ม",
    "Dark Metal Stairs": "บันไดโลหะสีเข้ม",
    "Dark Metal Wall": "กำแพงโลหะสีเข้ม",
    "Grid Air duct": "ท่ออากาศแบบตาข่าย",
    "Iron Beam": "คานเหล็ก",
    "Iron Beam Junction": "จุดต่อคานเหล็ก",
    "Light Metal Floor": "พื้นโลหะสีอ่อน",
    "Light Metal Pressure Plate": "แผ่นกดโลหะสีอ่อน",
    "Light Metal Slab": "แผ่นพื้นโลหะสีอ่อน",
    "Light Metal Stairs": "บันไดโลหะสีอ่อน",
    "Light Metal Wall": "กำแพงโลหะสีอ่อน",
    "Moist Paving": "บล็อกปูพื้นชื้น",
    "Moist Paving Pressure Plate": "แผ่นกดปูพื้นชื้น",
    "Moist Paving Slab": "แผ่นพื้นปูพื้นชื้น",
    "Moist Paving Stairs": "บันไดปูพื้นชื้น",
    "Moist Paving Wall": "กำแพงปูพื้นชื้น",
    "Old Bricks": "อิฐเก่า",
    "Old Bricks Pressure Plate": "แผ่นกดอิฐเก่า",
    "Old Bricks Slab": "แผ่นพื้นอิฐเก่า",
    "Old Bricks Stairs": "บันไดอิฐเก่า",
    "Old Bricks Wall": "กำแพงอิฐเก่า",
    "Old Large Bricks": "อิฐใหญ่เก่า",
    "Old Large Bricks Pressure Plate": "แผ่นกดอิฐใหญ่เก่า",
    "Old Large Bricks Slab": "แผ่นพื้นอิฐใหญ่เก่า",
    "Old Large Bricks Stairs": "บันไดอิฐใหญ่เก่า",
    "Old Large Bricks Wall": "กำแพงอิฐใหญ่เก่า",
    "Paving Stones": "หินปูพื้น",
    "Paving Stones Pressure Plate": "แผ่นกดหินปูพื้น",
    "Paving Stones Slab": "แผ่นพื้นหินปูพื้น",
    "Paving Stones Stairs": "บันไดหินปูพื้น",
    "Paving Stones Wall": "กำแพงหินปูพื้น",
    "Pink Wallpaper": "วอลเปเปอร์สีชมพู",
    "Pink Wallpaper With Plinth": "วอลเปเปอร์สีชมพูพร้อมบัวพื้น",
    "Pink Wallpaper Slab": "แผ่นพื้นวอลเปเปอร์สีชมพู",
    "Pink Wallpaper Stairs": "บันไดวอลเปเปอร์สีชมพู",
    "Plate": "แผ่นโลหะ",
    "Polished Basalt": "บะซอลต์ขัดมัน",
    "Polished Basalt Pressure Plate": "แผ่นกดบะซอลต์ขัดมัน",
    "Polished Basalt Slab": "แผ่นพื้นบะซอลต์ขัดมัน",
    "Polished Basalt Stairs": "บันไดบะซอลต์ขัดมัน",
    "Polished Basalt Wall": "กำแพงบะซอลต์ขัดมัน",
    "Polished Paving": "บล็อกปูพื้นขัดมัน",
    "Polished Paving Pressure Plate": "แผ่นกดปูพื้นขัดมัน",
    "Polished Paving Slab": "แผ่นพื้นปูพื้นขัดมัน",
    "Polished Paving Stairs": "บันไดปูพื้นขัดมัน",
    "Polished Paving Wall": "กำแพงปูพื้นขัดมัน",
    "Polished Red Sandstone": "หินทรายแดงขัดมัน",
    "Polished Red Sandstone Pressure Plate": "แผ่นกดหินทรายแดงขัดมัน",
    "Polished Red Sandstone Slab": "แผ่นพื้นหินทรายแดงขัดมัน",
    "Polished Red Sandstone Stairs": "บันไดหินทรายแดงขัดมัน",
    "Polished Red Sandstone Wall": "กำแพงหินทรายแดงขัดมัน",
    "Polished Sandstone": "หินทรายขัดมัน",
    "Polished Sandstone Pressure Plate": "แผ่นกดหินทรายขัดมัน",
    "Polished Sandstone Slab": "แผ่นพื้นหินทรายขัดมัน",
    "Polished Sandstone Stairs": "บันไดหินทรายขัดมัน",
    "Polished Sandstone Wall": "กำแพงหินทรายขัดมัน",
    "Rusty Door": "ประตูสนิม",
    "Rusty Large Suspended Stairs": "บันไดแขวนใหญ่สนิม",
    "Rusty Plate": "แผ่นโลหะสนิม",
    "Rusty Plate Pressure Plate": "แผ่นกดโลหะสนิม",
    "Rusty Plate Slab": "แผ่นพื้นโลหะสนิม",
    "Rusty Plate Stairs": "บันไดโลหะสนิม",
    "Rusty Plate Wall": "กำแพงโลหะสนิม",
    "Rusty Rungs": "บันไดราวสนิม",
    "Rusty Suspended Stairs": "บันไดแขวนสนิม",
    "Rusty Wall Ladder": "บันไดผนังสนิม",
    "Skyblue Tiles": "กระเบื้องสีฟ้าท้องฟ้า",
    "Skyblue Tiles Pressure Plate": "แผ่นกดกระเบื้องสีฟ้าท้องฟ้า",
    "Skyblue Tiles Slab": "แผ่นพื้นกระเบื้องสีฟ้าท้องฟ้า",
    "Skyblue Tiles Stairs": "บันไดกระเบื้องสีฟ้าท้องฟ้า",
    "Skyblue Tiles Wall": "กำแพงกระเบื้องสีฟ้าท้องฟ้า",
    "Smooth Red Sandstone Pressure Plate": "แผ่นกดหินทรายแดงเรียบ",
    "Smooth Red Sandstone Wall": "กำแพงหินทรายแดงเรียบ",
    "Smooth Sandstone Pressure Plate": "แผ่นกดหินทรายเรียบ",
    "Smooth Sandstone Wall": "กำแพงหินทรายเรียบ",
    "Steel Beam": "คานเหล็กกล้า",
    "Steel Beam Junction": "จุดต่อคานเหล็กกล้า",
    "Steel Door": "ประตูเหล็กกล้า",
    "Steel Large Suspended Stairs": "บันไดแขวนใหญ่เหล็กกล้า",
    "Steel Rungs": "บันไดราวเหล็กกล้า",
    "Steel Suspended Stairs": "บันไดแขวนเหล็กกล้า",
    "Steel Terrace Chair": "เก้าอี้ระเบียงเหล็กกล้า",
    "Steel Terrace Table": "โต๊ะระเบียงเหล็กกล้า",
    "Steel Wall Ladder": "บันไดผนังเหล็กกล้า",
    "Sturdy Rusty Door": "ประตูสนิมแข็งแกร่ง",
    "Sturdy Steel Door": "ประตูเหล็กกล้าแข็งแกร่ง",
    "Sturdy White Steel Door": "ประตูเหล็กกล้าสีขาวแข็งแกร่ง",
    "Vent Air duct": "ท่ออากาศแบบช่องระบาย",
    "Warning Rusty Door": "ประตูสนิมป้ายเตือน",
    "Warning Steel Door": "ประตูเหล็กกล้าป้ายเตือน",
    "Warning White Steel Door": "ประตูเหล็กกล้าสีขาวป้ายเตือน",
    "Weared Bricks": "อิฐสึกหรอ",
    "Weared Bricks Pressure Plate": "แผ่นกดอิฐสึกหรอ",
    "Weared Bricks Slab": "แผ่นพื้นอิฐสึกหรอ",
    "Weared Bricks Stairs": "บันไดอิฐสึกหรอ",
    "Weared Bricks Wall": "กำแพงอิฐสึกหรอ",
    "Weared Large Bricks": "อิฐใหญ่สึกหรอ",
    "Weared Large Bricks Pressure Plate": "แผ่นกดอิฐใหญ่สึกหรอ",
    "Weared Large Bricks Slab": "แผ่นพื้นอิฐใหญ่สึกหรอ",
    "Weared Large Bricks Stairs": "บันไดอิฐใหญ่สึกหรอ",
    "Weared Large Bricks Wall": "กำแพงอิฐใหญ่สึกหรอ",
    "White / Blue Wallpaper": "วอลเปเปอร์สีขาว/น้ำเงิน",
    "White / Blue Wallpaper With Plinth": "วอลเปเปอร์สีขาว/น้ำเงินพร้อมบัวพื้น",
    "White / Blue Wallpaper Slab": "แผ่นพื้นวอลเปเปอร์สีขาว/น้ำเงิน",
    "White / Blue Wallpaper Stairs": "บันไดวอลเปเปอร์สีขาว/น้ำเงิน",
    "White Concrete Paving": "บล็อกปูพื้นคอนกรีตสีขาว",
    "White Concrete Paving Pressure Plate": "แผ่นกดปูพื้นคอนกรีตสีขาว",
    "White Concrete Paving Slab": "แผ่นพื้นปูพื้นคอนกรีตสีขาว",
    "White Concrete Paving Stairs": "บันไดปูพื้นคอนกรีตสีขาว",
    "White Concrete Paving Wall": "กำแพงปูพื้นคอนกรีตสีขาว",
    "White / Green Wallpaper": "วอลเปเปอร์สีขาว/เขียว",
    "White / Green Wallpaper With Plinth": "วอลเปเปอร์สีขาว/เขียวพร้อมบัวพื้น",
    "White / Green Wallpaper Slab": "แผ่นพื้นวอลเปเปอร์สีขาว/เขียว",
    "White / Green Wallpaper Stairs": "บันไดวอลเปเปอร์สีขาว/เขียว",
    "White Steel Door": "ประตูเหล็กกล้าสีขาว",
    "Yellow-Grey Tiles": "กระเบื้องสีเหลือง-เทา",
    "Yellow-Grey Tiles Pressure Plate": "แผ่นกดกระเบื้องสีเหลือง-เทา",
    "Yellow-Grey Tiles Slab": "แผ่นพื้นกระเบื้องสีเหลือง-เทา",
    "Yellow-Grey Tiles Stairs": "บันไดกระเบื้องสีเหลือง-เทา",
    "Yellow-Grey Tiles Wall": "กำแพงกระเบื้องสีเหลือง-เทา",
    "Locker": "ล็อกเกอร์",
    "Tall Locker": "ล็อกเกอร์สูง",
    "Wooden Crate": "ลังไม้",
    "This locker is now locked!": "ล็อกเกอร์นี้ถูกล็อกแล้ว!",
    "This locker is locked.": "ล็อกเกอร์นี้ถูกล็อกอยู่",
    "This locker is now unlocked!": "ล็อกเกอร์นี้ถูกปลดล็อกแล้ว!",
    "This locker is not yours!": "ล็อกเกอร์นี้ไม่ใช่ของคุณ!",
    "Sitting down is currently disabled in this version.": "การนั่งลงถูกปิดใช้งานในเวอร์ชันนี้",
    "EmbellishCraft - Building": "EmbellishCraft - การก่อสร้าง",
    "EmbellishCraft - Furniture": "EmbellishCraft - เฟอร์นิเจอร์",
    "EmbellishCraft": "EmbellishCraft",
    "EmbellishCraft - Industrial": "EmbellishCraft - อุตสาหกรรม",
    "EmbellishCraft - Lights": "EmbellishCraft - แสงสว่าง",
    "EmbellishCraft - Rocks": "EmbellishCraft - หิน",
    "Blue Tiles": "กระเบื้องสีน้ำเงิน",
    "Blue Tiles Pressure Plate": "แผ่นกดกระเบื้องสีน้ำเงิน",
    "Blue Tiles Slab": "แผ่นพื้นกระเบื้องสีน้ำเงิน",
    "Blue Tiles Stairs": "บันไดกระเบื้องสีน้ำเงิน",
    "Blue Tiles Wall": "กำแพงกระเบื้องสีน้ำเงิน",
    "Light Blue Tiles": "กระเบื้องสีฟ้าอ่อน",
    "Light Blue Tiles Pressure Plate": "แผ่นกดกระเบื้องสีฟ้าอ่อน",
    "Light Blue Tiles Slab": "แผ่นพื้นกระเบื้องสีฟ้าอ่อน",
    "Light Blue Tiles Stairs": "บันไดกระเบื้องสีฟ้าอ่อน",
    "Light Blue Tiles Wall": "กำแพงกระเบื้องสีฟ้าอ่อน",
    "Orange Tiles": "กระเบื้องสีส้ม",
    "Orange Tiles Pressure Plate": "แผ่นกดกระเบื้องสีส้ม",
    "Orange Tiles Slab": "แผ่นพื้นกระเบื้องสีส้ม",
    "Orange Tiles Stairs": "บันไดกระเบื้องสีส้ม",
    "Orange Tiles Wall": "กำแพงกระเบื้องสีส้ม",
    "Red Tiles": "กระเบื้องสีแดง",
    "Red Tiles Pressure Plate": "แผ่นกดกระเบื้องสีแดง",
    "Red Tiles Slab": "แผ่นพื้นกระเบื้องสีแดง",
    "Red Tiles Stairs": "บันไดกระเบื้องสีแดง",
    "Red Tiles Wall": "กำแพงกระเบื้องสีแดง",
    "White Tiles": "กระเบื้องสีขาว",
    "White Tiles Pressure Plate": "แผ่นกดกระเบื้องสีขาว",
    "White Tiles Slab": "แผ่นพื้นกระเบื้องสีขาว",
    "White Tiles Stairs": "บันไดกระเบื้องสีขาว",
    "White Tiles Wall": "กำแพงกระเบื้องสีขาว",
    "Yellow Tiles": "กระเบื้องสีเหลือง",
    "Yellow Tiles Pressure Plate": "แผ่นกดกระเบื้องสีเหลือง",
    "Yellow Tiles Slab": "แผ่นพื้นกระเบื้องสีเหลือง",
    "Yellow Tiles Stairs": "บันไดกระเบื้องสีเหลือง",
    "Yellow Tiles Wall": "กำแพงกระเบื้องสีเหลือง",
}

WOOD_FURNITURE = {
    "Chair": "เก้าอี้ไม้",
    "Fancy Door": "ประตูแฟนซีไม้",
    "Fancy Table": "โต๊ะแฟนซีไม้",
    "Large Suspended Stairs": "บันไดแขวนใหญ่ไม้",
    "Plain Door": "ประตูธรรมดาไม้",
    "Suspended Stairs": "บันไดแขวนไม้",
    "Table": "โต๊ะไม้",
    "Terrace Chair": "เก้าอี้ระเบียงไม้",
    "Terrace Table": "โต๊ะระเบียงไม้",
    "Wooden Crate": "ลังไม้",
}

def translate(val):
    if val in INDIVIDUAL:
        return INDIVIDUAL[val]

    # Beds: Color Wood Fancy Bed
    m = re.match(r'^([\w ]+?) (Acacia|Birch|Crimson|Dark Oak|Jungle|Oak|Spruce|Warped) Fancy Bed$', val)
    if m:
        c = COLORS.get(m.group(1), m.group(1))
        w = WOODS.get(m.group(2), m.group(2))
        return f"เตียงแฟนซีไม้{w}{c}"

    # Couch
    m = re.match(r'^([\w ]+?) Couch$', val)
    if m:
        c = COLORS.get(m.group(1), m.group(1))
        return f"โซฟา{c}"

    # Pillow
    m = re.match(r'^([\w ]+?) Pillow$', val)
    if m:
        c = COLORS.get(m.group(1), m.group(1))
        return f"หมอน{c}"

    # Table Lamp (Manual)
    m = re.match(r'^([\w ]+?) Table Lamp \(Manual\)$', val)
    if m:
        c = COLORS.get(m.group(1), m.group(1))
        return f"โคมตั้งโต๊ะ{c} (ควบคุมด้วยตนเอง)"

    # Table Lamp
    m = re.match(r'^([\w ]+?) Table Lamp$', val)
    if m:
        c = COLORS.get(m.group(1), m.group(1))
        return f"โคมตั้งโต๊ะ{c}"

    # Wood furniture: Wood Type
    for wood_en, wood_th in WOODS.items():
        for furn_en, furn_th in WOOD_FURNITURE.items():
            if val == f"{wood_en} {furn_en}":
                return f"{furn_th}{wood_th}"

    # Metal corrugated plate
    m = re.match(r'^([\w ]+?) Corrugated Metal Plate Fence Gate$', val)
    if m:
        c = COLORS.get(m.group(1), m.group(1))
        return f"ประตูรั้วแผ่นเหล็กลูกฟูก{c}"
    m = re.match(r'^([\w ]+?) Corrugated Metal Plate Fence$', val)
    if m:
        c = COLORS.get(m.group(1), m.group(1))
        return f"รั้วแผ่นเหล็กลูกฟูก{c}"
    m = re.match(r'^([\w ]+?) Corrugated Metal Plate Pressure Plate$', val)
    if m:
        c = COLORS.get(m.group(1), m.group(1))
        return f"แผ่นกดเหล็กลูกฟูก{c}"
    m = re.match(r'^([\w ]+?) Corrugated Metal Plate Slab$', val)
    if m:
        c = COLORS.get(m.group(1), m.group(1))
        return f"แผ่นพื้นเหล็กลูกฟูก{c}"
    m = re.match(r'^([\w ]+?) Corrugated Metal Plate Stairs$', val)
    if m:
        c = COLORS.get(m.group(1), m.group(1))
        return f"บันไดเหล็กลูกฟูก{c}"
    m = re.match(r'^([\w ]+?) Corrugated Metal Plate Wall$', val)
    if m:
        c = COLORS.get(m.group(1), m.group(1))
        return f"กำแพงเหล็กลูกฟูก{c}"
    m = re.match(r'^([\w ]+?) Corrugated Metal Plate$', val)
    if m:
        c = COLORS.get(m.group(1), m.group(1))
        return f"แผ่นเหล็กลูกฟูก{c}"

    # Stone variants (ordered so Red Sandstone checked before Red/Sandstone)
    ordered_stones = [
        "Red Sandstone", "Andesite", "Basalt", "Diorite", "Gneiss",
        "Granite", "Jade", "Larvikite", "Marble", "Sandstone",
        "Slate", "Terracotta"
    ]
    # Sort suffixes by length desc to match longest first
    sorted_suf = sorted(STONE_SUFFIXES.keys(), key=len, reverse=True)

    for stone_en in ordered_stones:
        stone_th = STONES[stone_en]
        if val == stone_en:
            return stone_th
        if val == f"Polished {stone_en}":
            return f"{stone_th}ขัดมัน"
        if val == f"Polished {stone_en} Pressure Plate":
            return f"แผ่นกด{stone_th}ขัดมัน"
        if val == f"Polished {stone_en} Slab":
            return f"แผ่นพื้น{stone_th}ขัดมัน"
        if val == f"Polished {stone_en} Stairs":
            return f"บันได{stone_th}ขัดมัน"
        if val == f"Polished {stone_en} Wall":
            return f"กำแพง{stone_th}ขัดมัน"
        if val == f"Smooth {stone_en}":
            return f"{stone_th}เรียบ"
        if val == f"Smooth {stone_en} Pressure Plate":
            return f"แผ่นกด{stone_th}เรียบ"
        if val == f"Smooth {stone_en} Slab":
            return f"แผ่นพื้น{stone_th}เรียบ"
        if val == f"Smooth {stone_en} Stairs":
            return f"บันได{stone_th}เรียบ"
        if val == f"Smooth {stone_en} Wall":
            return f"กำแพง{stone_th}เรียบ"
        for suf_en in sorted_suf:
            if val == f"{stone_en} {suf_en}":
                suf_th = STONE_SUFFIXES[suf_en]
                if " " in suf_th:
                    parts = suf_th.split(" ", 1)
                    return f"{stone_th}{parts[0]}{parts[1]}"
                return f"{stone_th}{suf_th}"

    return None


with open("C:/github/minecraft-mod-in-thai/decress_thai/embellishcraft/lang/th_th.json", encoding="utf-8") as f:
    data = json.load(f)

translated = 0
already_thai = 0
skipped = 0
not_translated = []

result = {}
for k, v in data.items():
    if any('฀' <= c <= '๿' for c in v):
        result[k] = v
        already_thai += 1
        continue
    t = translate(v)
    if t is not None:
        result[k] = t
        translated += 1
    else:
        result[k] = v
        skipped += 1
        not_translated.append(f"{k}: {v}")

with open("C:/github/minecraft-mod-in-thai/decress_thai/embellishcraft/lang/th_th.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"translated={translated}, already_thai={already_thai}, skipped={skipped}")
if not_translated:
    print("NOT TRANSLATED:")
    for x in not_translated:
        print(x)
