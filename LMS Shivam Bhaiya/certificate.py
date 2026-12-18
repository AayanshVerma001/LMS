import os
from tkinter import filedialog, messagebox
import database
import progress

try:
    from PIL import Image, ImageDraw
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

def upload_sample():
    path = filedialog.askopenfilename(title="Certificate Sample Select Karein (PNG/JPG)")
    if path:
        database.set_setting("cert_sample", path)
        messagebox.showinfo("Saved", "Certificate sample save ho gaya!")

def download_certificate(user):
    prog = progress.get_student_progress(user["email"])
    if not prog["eligible"]:
        messagebox.showerror("Locked", f"Certificate locked hai! Aapka score {prog['score_pct']:.1f}% hai (min 50% required).")
        return
    if user["fee_status"] != "Paid":
        messagebox.showerror("Payment Pending", "Certificate download karne ke liye Fee Paid honi chahiye.")
        return

    sample = database.get_setting("cert_sample", "")
    ext = ".png" if (HAS_PIL and sample and os.path.exists(sample)) else ".html"
    save_path = filedialog.asksaveasfilename(defaultextension=ext, initialfile=f"{user['name']}_Certificate")
    if not save_path:
        return

    date_now = database.today_str()
    if ext == ".png":
        img = Image.open(sample).convert("RGB")
        draw = ImageDraw.Draw(img)
        w, h = img.size
        draw.text((w // 2 - 120, h // 2 - 20), user["name"], fill="black")
        draw.text((w // 2 - 80, h // 2 + 40), f"Date: {date_now}", fill="black")
        img.save(save_path)
    else:
        html = f"""<html><body style="text-align:center; border:8px solid #1E3A8A; padding:50px; font-family:Arial;">
        <h1>LAGVIORA ACADEMY</h1><h2>Certificate of Completion</h2>
        <p>This certifies that</p><h1>{user['name']}</h1>
        <p>has completed <b>{user['course']}</b> with {prog['score_pct']:.1f}% score.</p>
        <p>Date: {date_now}</p></body></html>"""
        with open(save_path, "w", encoding="utf-8") as f:
            f.write(html)

    messagebox.showinfo("Success", f"Certificate save ho gaya:\n{save_path}")