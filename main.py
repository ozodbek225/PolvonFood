import os
import logging
import json
import datetime
import asyncio
from datetime import timezone, timedelta
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

from config import TOKEN, ADMIN_CHANNEL_ID, ADMIN_CONTACT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Init bot & dispatcher ---
bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- Menu (rasm URL bilan) ---
MENU = {
    "Hot-doglar": {
        "Hot-dog Klassik": {
            "price": 1800.0,
            "image": "https://imgs.search.brave.com/Q28CNLvS6mYM2lB4N2CIhbHV7rY0eTUbjdGAybB2n3o/rs:fit:500:0:1:0/g:ce/aHR0cHM6Ly93d3cu/cnVtYWhtZXNpbi5j/b20vd3AtY29udGVu/dC91cGxvYWRzLzIw/MjMvMDgvaG90LWRv/Zy0zMDB4MjAwLmpw/ZWc"
        },
        "Hot-dog Qirollik (cheddar)": {
            "price": 2500.0,
            "image": "https://imgs.search.brave.com/NgpJP-CuBJhk5VcesQfEEiw2Fu2pXQf0TDi8cob7_es/rs:fit:500:0:1:0/g:ce/aHR0cHM6Ly90NC5m/dGNkbi5uZXQvanBn/LzE0LzI1LzMwLzIz/LzM2MF9GXzE0MjUz/MDIzNjdfR3NzUm14/ZjdWOVBuMGxTYnQw/c3haQmpJckVJUDR6/UlIuanBn"
        },
        "Hot-dog Mini (2 dona)": {
            "price": 3000.0,
            "image": "https://imgs.search.brave.com/Ab5wB1dnZbClnTbErKeYLFDmbonTmSaoDetIt2wVWcU/rs:fit:500:0:1:0/g:ce/aHR0cHM6Ly90My5m/dGNkbi5uZXQvanBn/LzE1LzE0Lzg2Lzk0/LzM2MF9GXzE1MTQ4/Njk0NTdfTXZNd21S/R3VZS0lNUnpxYkpY/TnFtcGRGcXZQd0JY/ekMuanBn"
        }
    },
    "Ichimliklar": {
        "Cola 1.5L": {
            "price": 1200.0,
            "image": "https://imgs.search.brave.com/pwPzitK__4cLDOCFA-LMNbqhlNYE5lwlLDkzXQvPWW4/rs:fit:500:0:1:0/g:ce/aHR0cHM6Ly9pbWFn/ZXMudW5zcGxhc2gu/Y29tL3Bob3RvLTE1/NjcxMDM0NzI2Njct/Njg5OGYzYTc5Y2Yy/P2ZtPWpwZyZxPTYw/Jnc9MzAwMCZpeGxp/Yj1yYi00LjEuMCZp/eGlkPU0zd3hNakEz/ZkRCOE1IeHpaV0Z5/WTJoOE9IeDhZMjlq/WVNVeU1HTnZiR0Y4/Wlc1OE1IeDhNSHg4/ZkRBPQ"
        },
        "Fanta 1.5L": {
            "price": 1200.0,
            "image": "https://imgs.search.brave.com/8WLNXAqJSid9pruVkf4lUdbWrStDty8BhCxnCXu5D-A/rs:fit:500:0:1:0/g:ce/aHR0cHM6Ly90aHVt/YnMuZHJlYW1zdGlt/ZS5jb20vYi9mYW50/YS1vcmFuZ2UtbGVt/b25hZGUtc29mdC1k/cmluay1ib3R0bGUt/aWNlLWN1YmVzLXBv/cnRyYWl0LWZvcm1h/dC1zdHV0dGdhcnQt/Z2VybWFueS1qYW51/YXJ5LTIzMjM0MTQz/MS5qcGc"
        },
        "Mineral Suv 0.5L": {
            "price": 400.0,
            "image": "https://imgs.search.brave.com/EXNG1pjvqKK_IHl1nY8U6n711UpQUTBZFR5zT54brnU/rs:fit:500:0:1:0/g:ce/aHR0cHM6Ly90NC5m/dGNkbi5uZXQvanBn/LzE2LzE2LzcxLzA1/LzM2MF9GXzE2MTY3/MTA1ODJfYVdlTGYz/V0RpVXVqdzNIbFVr/NjVMVUphTmJqZE1k/c2wuanBn"
        }
    },
    "Fast Food": {
        "Kartoshka Fri (orta)": {
            "price": 1500.0,
            "image": "https://imgs.search.brave.com/xOWVwPb7tnJFJf5pk7_oTctF2u1SYzgSn8DivkMPsqc/rs:fit:500:0:1:0/g:ce/aHR0cHM6Ly9zb3Ru/aS5ydS93cC1jb250/ZW50L3VwbG9hZHMv/MjAyMy8wOC9rYXJ0/b2ZlbC1mcmktbWFr/ZG9uYWxkcy0xLndl/YnA"
        },
        "Burger Klassik": {
            "price": 2800.0,
            "image": "https://imgs.search.brave.com/3VB54jRculG6IOuqAf3OxCTpnlZPTX5aN65AyKef0pQ/rs:fit:500:0:1:0/g:ce/aHR0cHM6Ly93d3cu/a29jaC1taXQuZGUv/YXBwL3VwbG9hZHMv/MjAyMi8wOC9jaG9y/aXpvX2J1cmdlci5q/cGc"
        }
    }
}

# --- File names for persistence ---
ORDER_COUNTER_FILE = "order_counter.txt"
ORDERS_JSON = "orders.json"
ORDERS_LOG = "orders_log.txt"

# --- FSM states ---
class OrderStates(StatesGroup):
    choosing_main = State()
    choosing_category = State()
    awaiting_quantity = State()
    viewing_cart = State()
    awaiting_name = State()
    awaiting_contact = State()
    awaiting_location = State()

# --- Keyboards ---
def main_reply_kb():
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🌭 Hot-doglar"), KeyboardButton(text="🥤 Ichimliklar")],
            [KeyboardButton(text="🍔 Fast Food"), KeyboardButton(text="🛒 Savatni ko'rish")],
            [KeyboardButton(text="📞 Biz bilan bog'lanish")]
        ],
        resize_keyboard=True
    )
    return kb

def category_reply_kb(category: str):
    buttons = [[KeyboardButton(text=item)] for item in MENU[category].keys()]
    buttons.append([KeyboardButton(text="⬅️ Ortga")])
    buttons.append([KeyboardButton(text="🛒 Savatni ko'rish")])
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

# --- Persistence helpers ---
def get_next_order_number():
    try:
        with open(ORDER_COUNTER_FILE, "r", encoding="utf-8") as f:
            n = int(f.read().strip())
    except Exception:
        n = 0
    n += 1
    with open(ORDER_COUNTER_FILE, "w", encoding="utf-8") as f:
        f.write(str(n))
    return n

def log_order_to_json(data: dict):
    try:
        with open(ORDERS_JSON, "r", encoding="utf-8") as f:
            arr = json.load(f)
    except Exception:
        arr = []
    arr.append(data)
    with open(ORDERS_JSON, "w", encoding="utf-8") as f:
        json.dump(arr, f, ensure_ascii=False, indent=2)

# --- Utility: safe_text ---
def safe_text(message: types.Message) -> str:
    """Return stripped text or empty string if None."""
    txt = getattr(message, "text", None)
    if txt is None:
        return ""
    return txt.strip()

# --- /start handler ---
@dp.message(Command("start"))
async def start_handler(message: types.Message, state: FSMContext):
    text = (
        "Assalomu alaykum! 👋\n"
        "Polvon HotDog ga xush kelibsiz — mazali taomlarimizni tanlang.\n"
        "Quyidagilardan birini bosing:"
    )
    await message.answer(text, reply_markup=main_reply_kb())
    await state.clear()
    await state.set_state(OrderStates.choosing_main)
    logger.info(f"/start: user {message.from_user.id}")

# --- Main menu handler (reply) ---
@dp.message(OrderStates.choosing_main)
async def main_menu_handler(message: types.Message, state: FSMContext):
    txt = safe_text(message)
    if txt == "🌭 Hot-doglar":
        await message.answer("Hot-doglar bo'limi — quyidagilardan birini tanlang:", reply_markup=category_reply_kb("Hot-doglar"))
        await state.set_state(OrderStates.choosing_category)
        await state.update_data(category="Hot-doglar")
    elif txt == "🥤 Ichimliklar":
        await message.answer("Ichimliklar bo'limi — tanlang:", reply_markup=category_reply_kb("Ichimliklar"))
        await state.set_state(OrderStates.choosing_category)
        await state.update_data(category="Ichimliklar")
    elif txt == "🍔 Fast Food":
        await message.answer("Fast Food bo'limi — tanlang:", reply_markup=category_reply_kb("Fast Food"))
        await state.set_state(OrderStates.choosing_category)
        await state.update_data(category="Fast Food")
    elif txt == "🛒 Savatni ko'rish":
        data = await state.get_data()
        cart = data.get("cart", {})
        if not cart:
            await message.answer("Savat bo'sh. Avval mahsulot qo'shing.", reply_markup=main_reply_kb())
            return
        total = 0
        s = "🧾 Sizning savatingiz:\n"
        for name, d in cart.items():
            subtotal = d["price"] * d["qty"]
            total += subtotal
            s += f"{name} x{d['qty']} — {subtotal} UZS\n"
        s += f"\nJami: {total} UZS\n\nBuyurtmani davom ettirish uchun: \"Buyurtma berish\" yozing yoki kontaktni yuboring."
        kb = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="Buyurtma berish")],
                [KeyboardButton(text="Kontaktni yuborish", request_contact=True)],
                [KeyboardButton(text="⬅️ Ortga")]
            ],
            resize_keyboard=True, one_time_keyboard=True
        )
        await message.answer(s, reply_markup=kb)
        await state.set_state(OrderStates.viewing_cart)
    elif txt == "📞 Biz bilan bog'lanish":
        info = (
            "Biz bilan bog'lanish:\n"
            f"Telefon: {ADMIN_CONTACT}\n"
            "Instagram: @polvon_hotdog (misol uchun)\n"
            "Telegram: @polvon_hotdog_admin\n\n"
            "Savollar bo'lsa yozing — operatordan javob olasiz."
        )
        await message.answer(info, reply_markup=main_reply_kb())
    else:
        await message.answer("Iltimos, menyu tugmalaridan foydalaning.", reply_markup=main_reply_kb())

# --- Category item selected ---
@dp.message(OrderStates.choosing_category)
async def category_item_handler(message: types.Message, state: FSMContext):
    txt = safe_text(message)
    if txt == "⬅️ Ortga":
        await message.answer("Asosiy menyu:", reply_markup=main_reply_kb())
        await state.set_state(OrderStates.choosing_main)
        return
    if txt == "🛒 Savatni ko'rish":
        # reuse main handler by faking a /start-like flow
        await main_menu_handler(message, state)
        return

    data = await state.get_data()
    category = data.get("category")
    if category is None or txt not in MENU.get(category, {}):
        await message.answer("Iltimos, roʻyxatdan toʻgʻri taomni tanlang yoki Ortga tugmasini bosing.")
        return

    item = txt
    info = MENU[category][item]
    caption = f"{item}\nNarxi: {info['price']} UZS\nNechta olmoqchisiz? (raqam kiriting)"
    image = info.get("image") or None

    try:
        if image:
            await message.answer_photo(photo=image, caption=caption)
        else:
            await message.answer(caption)
    except Exception:
        await message.answer(caption)

    await state.update_data(selected_item={"category": category, "item": item})
    await state.set_state(OrderStates.awaiting_quantity)

# --- Quantity handler ---
@dp.message(OrderStates.awaiting_quantity)
async def quantity_handler(message: types.Message, state: FSMContext):
    txt = safe_text(message)
    if not txt.isdigit():
        await message.answer("Iltimos faqat son kiriting (masalan: 2).")
        return
    qty = int(txt)
    if qty <= 0:
        await message.answer("Iltimos, musbat son kiriting.")
        return
    data = await state.get_data()
    sel = data.get("selected_item")
    if not sel:
        await message.answer("Xatolik — iltimos yana tanlang.")
        await state.set_state(OrderStates.choosing_main)
        return

    cat = sel["category"]
    item = sel["item"]
    price = MENU[cat][item]["price"]
    cart = data.get("cart", {})

    if item in cart:
        cart[item]["qty"] += qty
    else:
        cart[item] = {"category": cat, "qty": qty, "price": price}

    await state.update_data(cart=cart)
    await message.answer(f"{qty} × {item} savatga qo'shildi ✅", reply_markup=category_reply_kb(cat))
    await state.set_state(OrderStates.choosing_category)

# --- Viewing cart state: handle "Buyurtma berish" or contact/button or fallback ---
@dp.message(OrderStates.viewing_cart)
async def viewing_cart_text(message: types.Message, state: FSMContext):
    txt = safe_text(message)
    if txt == "⬅️ Ortga":
        await message.answer("Asosiy menyu:", reply_markup=main_reply_kb())
        await state.set_state(OrderStates.choosing_main)
        return
    if txt == "Buyurtma berish":
        # move to ask name first
        await message.answer("Buyurtmani yakunlash uchun avvalo ismingizni yozing:")
        await state.set_state(OrderStates.awaiting_name)
        return
    # if contact sent, handled by F.contact handler below
    await message.answer("Iltimos menyudagi tugmalardan foydalaning yoki 'Buyurtma berish' tugmasini bosing.")

# --- Awaiting name ---
@dp.message(OrderStates.awaiting_name)
async def awaiting_name_handler(message: types.Message, state: FSMContext):
    name = safe_text(message)
    if not name:
        await message.answer("Iltimos ismingizni yozing (matn).")
        return
    await state.update_data(contact_name=name)
    # now ask for contact (request_contact)
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Kontaktni yuborish", request_contact=True)],
                  [KeyboardButton(text="Manually kiriting")]],
        resize_keyboard=True, one_time_keyboard=True
    )
    await message.answer("Telefon raqamingizni yuboring (Kontakt orqali tavsiya qilinadi) yoki 'Manually kiriting' ni bosing.", reply_markup=kb)
    await state.set_state(OrderStates.awaiting_contact)

# --- Contact handler (contact object) ---
@dp.message(F.contact, OrderStates.awaiting_contact)
async def contact_handler(message: types.Message, state: FSMContext):
    contact = message.contact
    phone = contact.phone_number
    name = contact.first_name or (await state.get_data()).get("contact_name")
    await state.update_data(contact_name=name, contact_phone=phone, contact_user_id=contact.user_id or message.from_user.id)
    # now ask for location
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Lokatsiyani yuborish", request_location=True)],
                  [KeyboardButton(text="Manzilni yozish")]],
        resize_keyboard=True, one_time_keyboard=True
    )
    await message.answer("Endi iltimos, yetkazib berish manzilingizni yuboring (lokatsiya yoki manzilingizni yozing):", reply_markup=kb)
    await state.set_state(OrderStates.awaiting_location)

# --- Contact fallback if manually typed phone ---
@dp.message(OrderStates.awaiting_contact)
async def contact_text_fallback(message: types.Message, state: FSMContext):
    txt = safe_text(message)
    if txt.lower() == "manually kiriting" or (any(ch.isdigit() for ch in txt) and len(txt) >= 5):
        # accept manual phone
        phone = txt if any(ch.isdigit() for ch in txt) else ""
        name = (await state.get_data()).get("contact_name") or message.from_user.first_name or "Noma'lum"
        await state.update_data(contact_name=name, contact_phone=phone, contact_user_id=message.from_user.id)
        kb = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="Lokatsiyani yuborish", request_location=True)],
                      [KeyboardButton(text="Manzilni yozish")]],
            resize_keyboard=True, one_time_keyboard=True
        )
        await message.answer("Telefon qabul qilindi. Lokatsiyani yuboring yoki manzilingizni yozing:", reply_markup=kb)
        await state.set_state(OrderStates.awaiting_location)
    else:
        await message.answer("Iltimos kontakt orqali yuboring yoki haqiqiy telefon raqam kiriting yoki 'Manually kiriting' tugmasini bosing.")

# --- Location handler (actual location) ---
@dp.message(F.location, OrderStates.awaiting_location)
async def location_handler(message: types.Message, state: FSMContext):
    location = message.location
    data = await state.get_data()
    cart = data.get("cart", {})
    if not cart:
        await message.answer("Savat bo'sh. Avval mahsulot qo'shing.", reply_markup=main_reply_kb())
        await state.clear()
        return

    total = 0
    lines = []
    for name, d in cart.items():
        subtotal = d["price"] * d["qty"]
        total += subtotal
        lines.append(f"{name} x{d['qty']} — {subtotal} UZS")

    order_number = get_next_order_number()
    order_text = f"Buyurtma #{order_number}\n\n"
    order_text += "\n".join(lines)
    order_text += f"\n\nJami: {total} UZS\n"
    order_text += f"Ism: {data.get('contact_name')}\n"
    order_text += f"Telefon: {data.get('contact_phone')}\n"
    order_text += f"User ID: {data.get('contact_user_id')}\n"
    order_text += f"Username: @{message.from_user.username or 'N/A'}\n"
    order_text += f"Lokatsiya: {location.latitude}, {location.longitude}\n"
    order_text += f"Vaqt: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"

    # send order to admin channel
    try:
        await bot.send_message(ADMIN_CHANNEL_ID, order_text)
        await bot.send_location(ADMIN_CHANNEL_ID, latitude=location.latitude, longitude=location.longitude)
    except Exception:
        logger.exception("Adminga yuborishda xatolik")

    # log to files
    with open(ORDERS_LOG, "a", encoding="utf-8") as f:
        f.write(order_text + "\n\n")
    log_order_to_json({
        "order_number": order_number,
        "timestamp": datetime.datetime.now().isoformat(),
        "user_id": data.get("contact_user_id"),
        "items": cart,
        "total": total,
        "contact": {"name": data.get("contact_name"), "phone": data.get("contact_phone")},
        "location": {"lat": location.latitude, "lon": location.longitude}
    })

    # final reply to user — receipt
    receipt = f"✅ Buyurtma qabul qilindi!\n\n{order_text}\nOperatorlarimiz tez orada bog'lanadi. Rahmat!"
    await message.answer(receipt, reply_markup=ReplyKeyboardRemove())
    await state.clear()

# --- Address text handler (instead of location) ---
@dp.message(OrderStates.awaiting_location)
async def address_text_handler(message: types.Message, state: FSMContext):
    addr = safe_text(message)
    data = await state.get_data()
    cart = data.get("cart", {})
    if not cart:
        await message.answer("Savat bo'sh. Avval mahsulot qo'shing.", reply_markup=main_reply_kb())
        await state.clear()
        return

    total = 0
    lines = []
    for name, d in cart.items():
        subtotal = d["price"] * d["qty"]
        total += subtotal
        lines.append(f"{name} x{d['qty']} — {subtotal} UZS")

    order_number = get_next_order_number()
    order_text = f"Buyurtma #{order_number}\n\n"
    order_text += "\n".join(lines)
    order_text += f"\n\nJami: {total} UZS\n"
    order_text += f"Ism: {data.get('contact_name')}\n"
    order_text += f"Telefon: {data.get('contact_phone')}\n"
    order_text += f"Manzil: {addr}\n"
    order_text += f"Vaqt: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"

    try:
        await bot.send_message(ADMIN_CHANNEL_ID, order_text)
    except Exception:
        logger.exception("Adminga yuborishda xatolik (address text)")

    with open(ORDERS_LOG, "a", encoding="utf-8") as f:
        f.write(order_text + "\n\n")
    log_order_to_json({
        "order_number": order_number,
        "timestamp": datetime.datetime.now().isoformat(),
        "user_id": data.get("contact_user_id"),
        "items": cart,
        "total": total,
        "contact": {"name": data.get("contact_name"), "phone": data.get("contact_phone")},
        "address_text": addr
    })

    receipt = f"✅ Buyurtma qabul qilindi!\n\n{order_text}\nOperatorlarimiz tez orada bog'lanadi. Rahmat!"
    await message.answer(receipt, reply_markup=ReplyKeyboardRemove())
    await state.clear()

# --- Default fallback ---
@dp.message()
async def fallback(message: types.Message, state: FSMContext):
    st = await state.get_state()
    if st is None:
        await message.answer("Salom! Boshlash uchun /start ni bosing.", reply_markup=main_reply_kb())
    else:
        await message.answer("Iltimos menyudagi tugmalardan foydalaning yoki /start bosing.", reply_markup=main_reply_kb())

# --- Reporting helpers: get today's orders and sums (Tashkent timezone UTC+5) ---
def tz_tashkent():
    return timezone(timedelta(hours=5))

def get_orders_between(start_dt: datetime.datetime, end_dt: datetime.datetime):
    """Return orders from orders.json between start_dt and end_dt (both aware datetimes)."""
    try:
        with open(ORDERS_JSON, "r", encoding="utf-8") as f:
            arr = json.load(f)
    except Exception:
        return []
    results = []
    for o in arr:
        ts = o.get("timestamp")
        if not ts:
            continue
        try:
            dt = datetime.datetime.fromisoformat(ts)
            # if naive, assume UTC? We'll compare naive to naive — convert to aware in same tz
        except Exception:
            continue
        results.append(o)
    # For simplicity, filter by date string (YYYY-MM-DD) if available
    filtered = []
    for o in results:
        ts = o.get("timestamp", "")
        if ts.startswith(start_dt.date().isoformat()):
            filtered.append(o)
    return filtered

async def send_daily_report(target_hour: int):
    """Send report for today's orders at target_hour (Tashkent local)."""
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    # compute current date in Tashkent
    now_tash = now_utc.astimezone(tz_tashkent())
    today_str = now_tash.date().isoformat()
    # load orders.json and compute for today
    try:
        with open(ORDERS_JSON, "r", encoding="utf-8") as f:
            arr = json.load(f)
    except Exception:
        arr = []
    count = 0
    total_sum = 0
    for o in arr:
        ts = o.get("timestamp", "")
        if ts.startswith(today_str):
            count += 1
            total_sum += o.get("total", 0)
    report_text = (
        f"📊 Hisobot ({today_str}) — soat {target_hour}:00 (Tashkent)\n\n"
        f"Bugungi buyurtmalar soni: {count}\n"
        f"Bugungi jami summa: {total_sum} UZS\n"
    )
    try:
        await bot.send_message(ADMIN_CHANNEL_ID, report_text)
    except Exception:
        logger.exception("Hisobotni yuborishda xatolik")

async def schedule_reports_loop():
    """Background task to send reports each day at 08:00 and 20:00 Tashkent time."""
    logger.info("Hisobotlar loop boshlanmoqda...")
    while True:
        now_utc = datetime.datetime.now(datetime.timezone.utc)
        now_tash = now_utc.astimezone(tz_tashkent())
        # Determine next run among 08:00 and 20:00
        targets = [8, 20]
        next_runs = []
        for h in targets:
            candidate = now_tash.replace(hour=h, minute=0, second=0, microsecond=0)
            if candidate <= now_tash:
                candidate = candidate + datetime.timedelta(days=1)
            # convert candidate to UTC
            candidate_utc = candidate.astimezone(datetime.timezone.utc)
            next_runs.append((candidate_utc, h))
        # pick earliest
        next_runs.sort(key=lambda x: x[0])
        next_time_utc, hour = next_runs[0]
        wait_seconds = (next_time_utc - now_utc).total_seconds()
        logger.info(f"Keyingi hisobot: soat {hour}:00 (Tashkent), kutish {wait_seconds} soniya")
        if wait_seconds > 0:
            await asyncio.sleep(wait_seconds)
        # send report for that hour
        try:
            await send_daily_report(hour)
        except Exception:
            logger.exception("Hisobot yuborishda xatolik (send_daily_report)")

# --- Startup & shutdown handlers to start background report task ---
async def on_startup():
    # start schedule_reports_loop as background task
    asyncio.create_task(schedule_reports_loop())
    logger.info("Bot started and reporting task scheduled.")

async def on_shutdown():
    await bot.session.close()
    logger.info("Bot stopped.")

# --- Run bot ---
if __name__ == "__main__":
    import asyncio
    try:
        loop = asyncio.get_event_loop()
        loop.create_task(on_startup())
        logger.info("Bot ishga tushmoqda...")
        loop.run_until_complete(dp.start_polling(bot))
    except KeyboardInterrupt:
        logger.info("Bot to'xtatildi")
    finally:
        loop.run_until_complete(on_shutdown())
