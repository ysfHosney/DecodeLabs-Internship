import customtkinter as ctk
import re

# ── Theme ──────────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ── Logic (same as your original) ─────────────────────────────────────────
def analyze_password(password):
    lower   = sum(c.islower()      for c in password)
    upper   = sum(c.isupper()      for c in password)
    digit   = sum(c.isdigit()      for c in password)
    special = sum(not c.isalnum()  for c in password)

    score = sum([
        lower   > 0,
        upper   > 0,
        digit   > 0,
        special > 0,
        len(password) >= 8,
    ])
    return score, lower, upper, digit, special


def strength_label(score):
    if score <= 2: return "Weak",        "#FF4C4C"
    if score == 3: return "Medium",      "#FFA500"
    if score == 4: return "Strong",      "#4CAF50"
    return             "Very Strong",    "#00E5FF"


def get_tips(low, up, dig, spec, password):
    tips = []
    if not low:              tips.append("• Add lowercase letters (a–z)")
    if not up:               tips.append("• Add uppercase letters (A–Z)")
    if not dig:              tips.append("• Add numbers (0–9)")
    if not spec:             tips.append("• Add special characters (!@#$…)")
    if len(password) < 8:   tips.append("• Use at least 8 characters")
    return tips


# ── App ────────────────────────────────────────────────────────────────────
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🔐 Password Strength Checker")
        self.geometry("520x620")
        self.resizable(False, False)
        self._build_ui()

    # ── UI ─────────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Header
        ctk.CTkLabel(self, text="🔐 Password Checker",
                     font=ctk.CTkFont(size=26, weight="bold")).pack(pady=(30, 4))
        ctk.CTkLabel(self, text="DecodeLabs · Cyber Security Project 1",
                     font=ctk.CTkFont(size=12), text_color="gray").pack()

        # Entry
        self.entry = ctk.CTkEntry(
            self, placeholder_text="Enter your password…",
            width=400, height=48,
            font=ctk.CTkFont(size=15),
            show="•"
        )
        self.entry.pack(pady=(24, 6))
        self.entry.bind("<KeyRelease>", lambda e: self._check())

        # Show / Hide toggle
        self.show_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(self, text="Show password", variable=self.show_var,
                        command=self._toggle_show,
                        font=ctk.CTkFont(size=12)).pack()

        # Strength bar
        self.bar = ctk.CTkProgressBar(self, width=400, height=14,
                                      corner_radius=8)
        self.bar.set(0)
        self.bar.pack(pady=(18, 4))

        # Strength label
        self.lbl_strength = ctk.CTkLabel(
            self, text="—",
            font=ctk.CTkFont(size=20, weight="bold"), text_color="gray"
        )
        self.lbl_strength.pack()

        # Score label
        self.lbl_score = ctk.CTkLabel(
            self, text="Score: 0 / 5",
            font=ctk.CTkFont(size=13), text_color="gray"
        )
        self.lbl_score.pack(pady=(2, 16))

        # Stats frame
        stats_frame = ctk.CTkFrame(self, width=420, corner_radius=12)
        stats_frame.pack(padx=40, pady=4, fill="x")

        self.stat_labels = {}
        stats = [
            ("🔡", "Lowercase"),
            ("🔠", "Uppercase"),
            ("🔢", "Digits"),
            ("✳️",  "Special"),
        ]
        for i, (icon, name) in enumerate(stats):
            row = ctk.CTkFrame(stats_frame, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=4)
            ctk.CTkLabel(row, text=f"{icon} {name}",
                         font=ctk.CTkFont(size=13), width=120,
                         anchor="w").pack(side="left")
            val = ctk.CTkLabel(row, text="0",
                               font=ctk.CTkFont(size=13, weight="bold"),
                               text_color="#888")
            val.pack(side="right")
            self.stat_labels[name] = val

        # Tips box
        self.tips_box = ctk.CTkTextbox(
            self, width=420, height=120,
            font=ctk.CTkFont(size=12),
            corner_radius=10, state="disabled"
        )
        self.tips_box.pack(padx=40, pady=16)

        # Clear button
        ctk.CTkButton(self, text="Clear", width=120, height=36,
                      fg_color="#333", hover_color="#555",
                      command=self._clear).pack(pady=(0, 20))

    # ── Logic ──────────────────────────────────────────────────────────────
    def _check(self):
        pw = self.entry.get()

        if not pw:
            self._reset(); return

        score, low, up, dig, spec = analyze_password(pw)
        label, color = strength_label(score)

        # bar
        self.bar.set(score / 5)
        self.bar.configure(progress_color=color)

        # strength text
        self.lbl_strength.configure(text=label, text_color=color)
        self.lbl_score.configure(text=f"Score: {score} / 5")

        # stats
        for name, val in zip(
            ["Lowercase", "Uppercase", "Digits", "Special"],
            [low, up, dig, spec]
        ):
            clr = "#4CAF50" if val > 0 else "#FF4C4C"
            self.stat_labels[name].configure(text=str(val), text_color=clr)

        # tips
        tips = get_tips(low, up, dig, spec, pw)
        self.tips_box.configure(state="normal")
        self.tips_box.delete("1.0", "end")
        if tips:
            self.tips_box.insert("end", "💡 Tips to improve:\n\n")
            self.tips_box.insert("end", "\n".join(tips))
        else:
            self.tips_box.insert("end", "✅ Great password! Nothing to improve.")
        self.tips_box.configure(state="disabled")

    def _toggle_show(self):
        self.entry.configure(show="" if self.show_var.get() else "•")

    def _clear(self):
        self.entry.delete(0, "end")
        self._reset()

    def _reset(self):
        self.bar.set(0)
        self.bar.configure(progress_color="#1f6aa5")
        self.lbl_strength.configure(text="—", text_color="gray")
        self.lbl_score.configure(text="Score: 0 / 5")
        for lbl in self.stat_labels.values():
            lbl.configure(text="0", text_color="#888")
        self.tips_box.configure(state="normal")
        self.tips_box.delete("1.0", "end")
        self.tips_box.configure(state="disabled")


# ── Run ────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    App().mainloop()
