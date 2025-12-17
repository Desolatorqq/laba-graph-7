# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageFilter
import colorsys

PANEL_W, PANEL_H = 320, 240
MAX_W, MAX_H = 1000, 800

def clamp255(x): 
    return max(0, min(255, int(round(x))))

def fnch_variant4(img, sigma=2.5):
    img = img.convert("RGB")
    w, h = img.size
    px = img.load()
    
    H = [[0.0]*h for _ in range(w)]
    S = [[0.0]*h for _ in range(w)]
    V = [[0.0]*h for _ in range(w)]
    
    for x in range(w):
        for y in range(h):
            r,g,b = px[x,y]
            hh,ss,vv = colorsys.rgb_to_hsv(r/255.0, g/255.0, b/255.0)
            H[x][y], S[x][y], V[x][y] = hh, ss, vv
            
    blur_px = img.filter(ImageFilter.GaussianBlur(radius=sigma)).load()
    
    out = Image.new("RGB", (w,h))
    outpx = out.load()
    mid_y = h // 2
    
    for x in range(w):
        for y in range(h):
            rb, gb, bb = blur_px[x,y]
            hb, sb, vb = colorsys.rgb_to_hsv(rb/255.0, gb/255.0, bb/255.0)
            
            if y < mid_y:
                h_res, s_res, v_res = H[x][y], sb, vb
            else:
                h_res, s_res, v_res = hb, sb, V[x][y]
            
            rr, gg, bb = colorsys.hsv_to_rgb(h_res, s_res, v_res)
            outpx[x,y] = (clamp255(rr*255), clamp255(gg*255), clamp255(bb*255))
    return out

def sharpen_in_rect(img, thresh):
    img = img.convert("RGB")
    w, h = img.size
    
    a, b = w // 2, h // 2
    x1, y1 = (w - a) // 2, (h - b) // 2
    x2, y2 = x1 + a, y1 + b
    
    kernel = [0, -1, 0, -1, 5, -1, 0, -1, 0]
    
    sharp_px = img.filter(ImageFilter.Kernel((3,3), kernel, scale=1)).load()
    orig_px = img.load()
    
    out = img.copy()
    outpx = out.load()
    
    for x in range(w):
        for y in range(h):
            if x1 <= x <= x2 and y1 <= y <= y2:
                r0, g0, b0 = orig_px[x,y]
                rs, gs, bs = sharp_px[x,y]
                
                if abs(rs - r0) > thresh or abs(gs - g0) > thresh or abs(bs - b0) > thresh:
                    outpx[x,y] = (clamp255(rs), clamp255(gs), clamp255(bs))
    return out

class App:
    def __init__(self, root):
        self.root = root
        root.title("Lab 7 - Variant 4")
        
        top = tk.Frame(root)
        top.pack(fill='x', padx=6, pady=4)
        
        tk.Button(top, text="Open", width=10, command=self.open_image).pack(side='left', padx=2)
        tk.Button(top, text="LPF (Blur)", width=12, command=self.do_fnch).pack(side='left', padx=2)
        tk.Button(top, text="Save LPF", width=10, command=self.save_fnch).pack(side='left', padx=2)
        
        tk.Button(top, text="HPF (Sharp)", width=12, command=self.do_sharp).pack(side='left', padx=12)
        tk.Label(top, text="Thresh:").pack(side='left')
        self.entry_thresh = tk.Entry(top, width=6)
        self.entry_thresh.insert(0,"20")
        self.entry_thresh.pack(side='left', padx=4)
        
        tk.Button(top, text="Save HPF", width=10, command=self.save_sharp).pack(side='right', padx=2)
        
        frame = tk.Frame(root)
        frame.pack(padx=6, pady=6)
        
        self.canv_o = tk.Canvas(frame, width=PANEL_W, height=PANEL_H, bg='gray')
        self.canv_f = tk.Canvas(frame, width=PANEL_W, height=PANEL_H, bg='gray')
        self.canv_s = tk.Canvas(frame, width=PANEL_W, height=PANEL_H, bg='gray')
        
        for c in (self.canv_o, self.canv_f, self.canv_s):
            c.pack(side='left', padx=6)
            
        self.orig = self.fnch = self.sharp = None
        self.tk_o = self.tk_f = self.tk_s = None

    def open_image(self):
        p = filedialog.askopenfilename()
        if not p: return
        im = Image.open(p).convert('RGB')
        if im.width > MAX_W or im.height > MAX_H:
            im.thumbnail((MAX_W, MAX_H), Image.LANCZOS)
        self.orig = im
        self.show(self.canv_o, im, 'tk_o')

    def show(self, canvas, img, attr):
        im = img.copy()
        im.thumbnail((PANEL_W-4, PANEL_H-4), Image.LANCZOS)
        tkimg = ImageTk.PhotoImage(im)
        canvas.delete("all")
        canvas.create_image(PANEL_W//2, PANEL_H//2, image=tkimg)
        setattr(self, attr, tkimg)

    def do_fnch(self):
        if not self.orig: return
        res = fnch_variant4(self.orig)
        self.fnch = res
        self.show(self.canv_f, res, 'tk_f')

    def do_sharp(self):
        if not self.orig: return
        try: thr = int(self.entry_thresh.get())
        except: thr = 0
        res = sharpen_in_rect(self.orig, thr)
        self.sharp = res
        self.show(self.canv_s, res, 'tk_s')

    def save_fnch(self):
        if self.fnch:
            p = filedialog.asksaveasfilename(defaultextension=".png")
            if p: self.fnch.save(p)

    def save_sharp(self):
        if self.sharp:
            p = filedialog.asksaveasfilename(defaultextension=".png")
            if p: self.sharp.save(p)

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()