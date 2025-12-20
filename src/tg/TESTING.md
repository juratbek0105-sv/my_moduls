# Telegram Bot Testing Guide

## Prerequisites
✅ Bot token is configured in odoo.conf: `8317616495:AAE_voCe0UiSrTcEtuKeVBWdQH7nLRrkICc`

## Step-by-Step Testing

### 1. Start Odoo

Open a terminal and run:

```powershell
cd c:\learning_management\odoo
python odoo-bin -c ..\conf\odoo.conf
```

Wait for the message: **"Telegram bot started (Odoo - Warehouse & Finance)"**

---

### 2. Upgrade the Module

**Option A - Command Line (Recommended):**
```powershell
cd c:\learning_management\odoo
python odoo-bin -c ..\conf\odoo.conf -u tg --stop-after-init
```

Then restart Odoo normally (Step 1 again)

**Option B - Web Interface:**
1. Go to http://localhost:8069
2. Apps → Remove "Apps" filter → Search "Telegram"
3. Click "Upgrade" on "Telegram Bot - Warehouse & Finance"

---

### 3. Test in Telegram

1. Open Telegram app
2. Search for your bot (use the bot username from @BotFather)
3. Send: `/start`

**Expected Response:**
```
👋 Добро пожаловать в Odoo Bot

Выберите раздел:

[📦 Склады] [📋 Заказы] [💰 Платежи]
```

---

### 4. Test Each Feature

#### Test Warehouse Menu:
1. Click **📦 Склады**
2. Try each option:
   - **а) Склады клиентов** → Should show client warehouse sum
   - **б) Свои склады** → Should show own warehouse sum
   - **д) Всего товаров** → Should show total sum

#### Test Orders Menu:
1. Click **📋 Заказы**
2. Try each option:
   - **е) Открытые заказы** → Shows order totals and unpaid amounts
   - **к) Статусы заказов** → Shows order list with delays

#### Test Payments Menu:
1. Click **💰 Платежи**
2. Try each option:
   - **ж) Просрочки (всего)** → Total overdue amount
   - **з) Просрочки (клиенты)** → Overdue by client with days
   - **и) Платежи поставщикам** → Upcoming payments

---

### 5. Troubleshooting

**Bot doesn't respond:**
- Check if Odoo is running
- Check Odoo logs for errors
- Verify bot token is correct

**"No data" or empty results:**
- This is normal if your database has no stock/orders/invoices yet
- Try adding some test data in Odoo

**Import errors:**
- Restart Odoo completely
- Make sure all dependencies are installed: `stock`, `sale`, `purchase`, `account`

**Error messages in bot:**
- Check Odoo terminal/logs for detailed error messages
- Look for Python exceptions or SQL errors

---

## Quick Verification Checklist

- [ ] Odoo is running
- [ ] Module is upgraded
- [ ] Bot responds to /start
- [ ] Main menu shows 3 buttons
- [ ] Warehouse menu works (а, б, д)
- [ ] Orders menu works (е, к)
- [ ] Payments menu works (ж, з, и)
- [ ] Back buttons work
- [ ] No errors in Odoo logs

---

## Sample Test Data

If you need test data, create in Odoo:
1. **Stock** → Add some products with quantities
2. **Sales** → Create a quotation/order
3. **Invoicing** → Create an invoice with due date in the past
4. **Purchase** → Create a vendor bill

Then test the bot again to see real data!
